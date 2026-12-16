
"""LexRAG: Egyptian Labor Law PDF extraction pipeline.

The original PDF is never modified.
Cleaned text is derived from PDF geometry and stored separately.
"""

import hashlib
import re
import unicodedata
import collections

import pymupdf

from .geom import is_mark, PUA


# ============================================================
# 1. CONFIGURATION
# ============================================================

SOURCE_PDF = (
    r"D:\lexRAG\data\raw\EG_LABOR_14_2025.pdf"
)

HEADER_Y = 166.5
SPACE_GAP = 1.5

DIGITS = (
    "٠١٢٣٤٥٦٧٨٩"
    "۰۱۲۳۴۵۶۷۸۹"
    "0123456789"
)

FE7X = {
    0xFE70: "\u064B",
    0xFE71: "\u064B",
    0xFE72: "\u064C",
    0xFE73: "\u064C",
    0xFE74: "\u064D",
    0xFE76: "\u064E",
    0xFE77: "\u064E",
    0xFE78: "\u064F",
    0xFE79: "\u064F",
    0xFE7A: "\u0650",
    0xFE7B: "\u0650",
    0xFE7C: "\u0651",
    0xFE7D: "\u0651",
    0xFE7E: "\u0652",
    0xFE7F: "\u0652",
}

HEADING_PATTERNS = [
    (
        "BOOK",
        re.compile(
            r"الكتاب\s+(الأول|الثانى|الثاني|الثالث|الرابع|الخامس)"
        ),
    ),
    (
        "PART",
        re.compile(
            r"الباب\s+(الأول|الثانى|الثاني|الثالث|الرابع|الخامس)"
        ),
    ),
    (
        "CHAPTER",
        re.compile(
            r"\(\s*الفصل\s+(الأول|الثانى|الثاني|الثالث|الرابع|الخامس|السادس|السابع|الثامن)\s*\)"
        ),
    ),
    (
        "BRANCH",
        re.compile(
            r"الفرع\s+(الأول|الثانى|الثاني|الثالث)"
        ),
    ),
]

ARTICLE_PATTERN = re.compile(
    r"مادة\s*\(\s*(\d+)\s*\)\s*:?"
)

HIERARCHY_LEVELS = {
    "BOOK": 0,
    "PART": 1,
    "CHAPTER": 2,
    "BRANCH": 3,
}


# ============================================================
# 2. PDF LOADING
# ============================================================

def open_pdf():
    """Open the PDF after validating its signature and final EOF."""

    with open(SOURCE_PDF, "rb") as file:
        original_bytes = file.read()

    if not original_bytes.startswith(b"%PDF-"):
        raise ValueError("Invalid PDF signature.")

    eof_position = original_bytes.rfind(b"%%EOF")

    if eof_position == -1:
        raise ValueError("PDF EOF marker not found.")

    pdf_end = eof_position + len(b"%%EOF")
    pdf_bytes = original_bytes[:pdf_end]

    trailing_bytes = len(original_bytes) - pdf_end
    file_hash = hashlib.sha256(original_bytes).hexdigest()

    document = pymupdf.open(
        stream=pdf_bytes,
        filetype="pdf",
    )

    metadata = {
        "sha256": file_hash,
        "trailing_bytes": trailing_bytes,
        "pdf_pages": len(document),
    }

    return document, metadata


# ============================================================
# 3. GEOMETRY-BASED TEXT EXTRACTION
# ============================================================

def build_lines(page, log):
    """Rebuild page lines using character geometry."""

    raw_dict = page.get_text("rawdict")
    characters = []

    for block in raw_dict["blocks"]:
        for line in block.get("lines", []):
            for span in line["spans"]:
                for char in span["chars"]:
                    x0, y0, x1, y1 = char["bbox"]

                    characters.append({
                        "c": char["c"],
                        "x0": x0,
                        "x1": x1,
                        "y1": y1,
                        "oy": char["origin"][1],
                    })

    header = [
        char for char in characters
        if char["y1"] <= HEADER_Y
    ]

    body = [
        char for char in characters
        if char["y1"] > HEADER_Y
    ]

    base_chars = [
        char for char in body
        if not is_mark(char["c"])
    ]

    marks = [
        char for char in body
        if is_mark(char["c"])
    ]

    # Group characters by baseline.
    base_chars.sort(key=lambda char: char["oy"])

    lines = []

    for char in base_chars:
        if (
            lines
            and abs(lines[-1]["y"] - char["oy"]) <= 3.0
        ):
            lines[-1]["chars"].append(char)
        else:
            lines.append({
                "y": char["oy"],
                "chars": [char],
            })

    # Arabic right-to-left visual ordering.
    for line in lines:
        line["chars"].sort(
            key=lambda char: -(
                (char["x0"] + char["x1"]) / 2
            )
        )

    # Attach combining marks to their base characters.
    for mark in marks:
        mark_x = (mark["x0"] + mark["x1"]) / 2

        best_char = None
        best_distance = 1e9

        for line in lines:
            vertical_distance = abs(
                line["y"] - mark["oy"]
            )

            if vertical_distance > 14:
                continue

            for char in line["chars"]:
                if char["c"] == " ":
                    continue

                inside = (
                    char["x0"] - 0.5
                    <= mark_x
                    <= char["x1"] + 0.5
                )

                distance = (
                    (0 if inside else 1000)
                    + abs(
                        (char["x0"] + char["x1"]) / 2
                        - mark_x
                    )
                    + vertical_distance
                )

                if distance < best_distance:
                    best_distance = distance
                    best_char = char

        if best_char is not None:
            best_char.setdefault("marks", []).append(
                mark["c"]
            )
        else:
            log["unattached_marks"] += 1

    output_lines = []

    for line in sorted(lines, key=lambda item: item["y"]):
        chars = line["chars"]
        text = ""

        for index, char in enumerate(chars):
            if (
                char["c"] == " "
                and 0 < index < len(chars) - 1
                and chars[index - 1]["c"] != " "
                and chars[index + 1]["c"] != " "
            ):
                gap = (
                    chars[index - 1]["x0"]
                    - chars[index + 1]["x1"]
                )

                if gap < SPACE_GAP:
                    log["spurious_spaces_removed"] += 1
                    continue

            text += char["c"]
            text += "".join(char.get("marks", []))

        output_lines.append(text)

    return output_lines, header


# ============================================================
# 4. TEXT CLEANING
# ============================================================

def clean_line(text, log):
    """Normalize extracted text while preserving display tatweel."""

    # Map isolated Arabic presentation-form diacritics first.
    for codepoint, replacement in FE7X.items():
        char = chr(codepoint)
        count = text.count(char)

        if count:
            log["pres_b_diacritics_mapped"] += count
            text = text.replace(char, replacement)

    # Map known private-use characters.
    pua_count = 0

    for original, replacement in PUA.items():
        pua_count += text.count(original)
        text = text.replace(original, replacement)

    log["pua_mapped"] += pua_count

    # Normalize Arabic presentation forms.
    text = unicodedata.normalize("NFKC", text)

    # Keep tatweel in display text.
    # Search normalization will be a separate stage.

    # Reverse digit runs from visual to logical order.
    def reverse_digits(match):
        log["digit_runs_reversed"] += 1

        return "".join(
            str(unicodedata.digit(char))
            for char in match.group(0)[::-1]
        )

    ARABIC_DIGITS = "٠١٢٣٤٥٦٧٨٩"
    PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"
    ASCII_DIGITS = "0123456789"

    REVERSED_DIGITS = ARABIC_DIGITS + PERSIAN_DIGITS

    def reverse_digits(match):
        log["digit_runs_reversed"] += 1

        return "".join(
            str(unicodedata.digit(char))
            for char in match.group(0)[::-1]
        )

    def normalize_ascii_digits(match):
        return "".join(
            str(unicodedata.digit(char))
            for char in match.group(0)
        )

    text = re.sub(
        "[" + REVERSED_DIGITS + "]+",
        reverse_digits,
        text,
    )

    text = re.sub(
        "[" + ASCII_DIGITS + "]+",
        normalize_ascii_digits,
        text,
)    
    # Restore logical parentheses.
    text = text.translate({
        ord("("): ")",
        ord(")"): "(",
    })

    text = re.sub(r"\s+", " ", text).strip()

    return text


# ============================================================
# 5. DOCUMENT LINE COLLECTION
# ============================================================


def collect_document_lines(document):
    """Extract raw and cleaned document lines separately."""

    document_lines = []
    total_log = collections.Counter()

    for page_index, page in enumerate(document):
        page_log = collections.Counter()

        lines, _ = build_lines(page, page_log)

        for line_index, raw_line in enumerate(lines):
            cleaned_line = clean_line(raw_line, page_log)

            if cleaned_line:
                document_lines.append({
                    "raw_text": raw_line,
                    "text": cleaned_line,
                    "page": page_index + 1,
                    "line": line_index,
                })

        total_log.update(page_log)

    return document_lines, total_log


# ============================================================
# 6. DOCUMENT EVENT DETECTION
# ============================================================

def detect_heading(text):
    """Return structural heading type if the line is a heading."""

    for heading_type, pattern in HEADING_PATTERNS:
        if pattern.fullmatch(text):
            return heading_type

    return None


def build_document_events(document_lines):
    """Detect article and structural heading events."""

    events = []
    index = 0

    while index < len(document_lines):
        current = document_lines[index]
        text = current["text"]

        article_match = ARTICLE_PATTERN.fullmatch(text)

        if article_match:
            events.append({
                "type": "ARTICLE",
                "number": int(article_match.group(1)),
                "page": current["page"],
                "line": current["line"],
            })

            index += 1
            continue

        heading_type = detect_heading(text)

        if heading_type:
            title_lines = []
            next_index = index + 1

            while next_index < len(document_lines):
                next_text = document_lines[next_index]["text"]

                is_article = ARTICLE_PATTERN.fullmatch(
                    next_text
                )

                is_heading = detect_heading(next_text)

                if is_article or is_heading:
                    break

                title_lines.append(next_text)
                next_index += 1

            events.append({
                "type": heading_type,
                "heading": text,
                "title": " ".join(title_lines),
                "page": current["page"],
                "line": current["line"],
            })

            index = next_index
            continue

        index += 1

    return events


# ============================================================
# 7. ARTICLE EXTRACTION AND HIERARCHY
# ============================================================

def build_articles(document_lines, events):
    """Build complete article records with hierarchy metadata."""

    position_index = {
        (line["page"], line["line"]): index
        for index, line in enumerate(document_lines)
    }

    hierarchy = {}
    articles = []

    for event_index, event in enumerate(events):
        event_type = event["type"]

        if event_type in HIERARCHY_LEVELS:
            level = HIERARCHY_LEVELS[event_type]

            for old_type, old_level in HIERARCHY_LEVELS.items():
                if old_level >= level:
                    hierarchy.pop(old_type, None)

            hierarchy[event_type] = event
            continue

        if event_type != "ARTICLE":
            continue

        start_position = (
            event["page"],
            event["line"],
        )

        start_index = position_index[start_position]

        if event_index + 1 < len(events):
            next_event = events[event_index + 1]

            end_position = (
                next_event["page"],
                next_event["line"],
            )

            end_index = position_index[end_position]
        else:
            end_index = len(document_lines)

        body_lines = document_lines[
            start_index + 1:end_index
        ]

        display_text = "\n".join(
            line["text"]
            for line in body_lines
        ).strip()

        page_end = (
            body_lines[-1]["page"]
            if body_lines
            else event["page"]
        )

        articles.append({
            "article_number": event["number"],
            "page_start": event["page"],
            "page_end": page_end,
            "printed_page_start": event["page"] + 1,
            "printed_page_end": page_end + 1,
            "display_text": display_text,
            "hierarchy": {
                key: {
                    "heading": value["heading"],
                    "title": value["title"],
                }
                for key, value in hierarchy.items()
            },
        })

    return articles


# ============================================================
# 8. VALIDATION
# ============================================================

def validate_articles(articles):
    """Run basic structural and completeness checks."""

    numbers = [
        article["article_number"]
        for article in articles
    ]

    expected = list(range(1, 299))

    empty_articles = [
        article for article in articles
        if not article["display_text"].strip()
    ]

    invalid_pages = [
        article for article in articles
        if article["page_end"] < article["page_start"]
    ]

    missing_book = [
        article for article in articles
        if "BOOK" not in article["hierarchy"]
    ]

    return {
        "total": len(articles),
        "unique": len(set(numbers)),
        "correct_sequence": numbers == expected,
        "empty_articles": len(empty_articles),
        "invalid_pages": len(invalid_pages),
        "missing_book": len(missing_book),
        "shortest_text": min(
            (len(a["display_text"]) for a in articles),
            default=0,
        ),
        "longest_text": max(
            (len(a["display_text"]) for a in articles),
            default=0,
        ),
    }


# ============================================================
# 9. PIPELINE ENTRY POINT
# ============================================================

def run_pipeline():
    document, metadata = open_pdf()

    try:
        document_lines, cleaning_log = (
            collect_document_lines(document)
        )

        events = build_document_events(document_lines)

        articles = build_articles(
            document_lines,
            events,
        )

        validation = validate_articles(articles)

        return {
            "metadata": metadata,
            "cleaning_log": dict(cleaning_log),
            "event_count": len(events),
            "articles": articles,
            "validation": validation,
        }

    finally:
        document.close()


def main():
    result = run_pipeline()

    print("=== PDF METADATA ===")
    print(result["metadata"])

    print("\n=== EVENT COUNTS ===")
    print("Total events:", result["event_count"])

    print("\n=== CLEANING LOG ===")
    print(result["cleaning_log"])

    print("\n=== VALIDATION ===")

    for key, value in result["validation"].items():
        print(f"{key}: {value}")

    print("\n=== SELECTED ARTICLES ===")

    articles = result["articles"]

    for number in [1, 2, 116, 117, 213, 242, 246, 298]:
        article = next(
            item for item in articles
            if item["article_number"] == number
        )

        print(
            f"\nArticle {number} | "
            f"Pages {article['page_start']}-{article['page_end']}"
        )

        print("Hierarchy:", article["hierarchy"])
        print("Text length:", len(article["display_text"]))


if __name__ == "__main__":
    main()
