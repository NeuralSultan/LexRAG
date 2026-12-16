
import pytest

from scripts.pipeline import run_pipeline
from collections import Counter

@pytest.fixture(scope="module")
def pipeline_result():
    return run_pipeline()


def test_article_count(pipeline_result):
    articles = pipeline_result["articles"]
    assert len(articles) == 298


def test_article_numbers_are_unique(pipeline_result):
    articles = pipeline_result["articles"]
    numbers = [article["article_number"] for article in articles]

    assert len(numbers) == len(set(numbers))


def test_article_sequence(pipeline_result):
    articles = pipeline_result["articles"]
    numbers = [article["article_number"] for article in articles]

    assert numbers == list(range(1, 299))


def test_no_empty_articles(pipeline_result):
    articles = pipeline_result["articles"]

    for article in articles:
        assert article["display_text"].strip() != ""


def test_valid_page_ranges(pipeline_result):
    articles = pipeline_result["articles"]

    for article in articles:
        assert article["page_start"] <= article["page_end"]
        assert 1 <= article["page_start"] <= 110
        assert 1 <= article["page_end"] <= 110


def test_all_articles_have_book(pipeline_result):
    articles = pipeline_result["articles"]

    for article in articles:
        assert "BOOK" in article["hierarchy"]


def test_hierarchy_levels_are_valid(pipeline_result):
    articles = pipeline_result["articles"]
    allowed_levels = {"BOOK", "PART", "CHAPTER", "BRANCH"}

    for article in articles:
        hierarchy = article["hierarchy"]

        assert set(hierarchy.keys()).issubset(allowed_levels)

        for level, details in hierarchy.items():
            assert isinstance(details, dict)
            assert details["heading"].strip() != ""
            assert details["title"].strip() != ""


def test_articles_242_to_245_have_no_part(pipeline_result):
    articles = pipeline_result["articles"]

    for article in articles[241:245]:
        assert "BOOK" in article["hierarchy"]
        assert "PART" not in article["hierarchy"]


def test_article_246_has_part(pipeline_result):
    article = pipeline_result["articles"][245]

    assert "BOOK" in article["hierarchy"]
    assert "PART" in article["hierarchy"]


def test_raw_and_cleaned_layers_are_separate():
    from scripts.pipeline import open_pdf, collect_document_lines

    document, _ = open_pdf()

    try:
        document_lines, _ = collect_document_lines(document)
    finally:
        document.close()

    assert len(document_lines) > 0

    for line in document_lines:
        assert "raw_text" in line
        assert "text" in line
        assert isinstance(line["raw_text"], str)
        assert isinstance(line["text"], str)
        assert line["page"] >= 1
        assert line["line"] >= 0



import unicodedata

from scripts.pipeline import clean_line, PUA, FE7X


def test_clean_line_normalizes_arabic_presentation_forms():
    log = Counter()
    raw = "\uFE8D"  # Arabic Letter Alef isolated form
    cleaned = clean_line(raw, log)

    assert cleaned == unicodedata.normalize("NFKC", raw)


def test_clean_line_maps_private_use_characters():
    log = Counter()

    original, replacement = next(iter(PUA.items()))

    cleaned = clean_line(original, log)

    assert cleaned == unicodedata.normalize("NFKC", replacement)
    assert log["pua_mapped"] == 1


def test_clean_line_reverses_digit_runs():
    log = Counter()
    cleaned = clean_line("٢٠٢٥", log)

    assert cleaned == "5202"
    assert log["digit_runs_reversed"] == 1


def test_clean_line_restores_parentheses():
    log = Counter()

    cleaned = clean_line(")اختبار(", log)

    assert cleaned == "(اختبار)"


def test_clean_line_preserves_tatweel():
    log = Counter()

    cleaned = clean_line("العمـل", log)

    assert "ـ" in cleaned




def test_clean_line_preserves_english_text():
    log = Counter()

    cleaned = clean_line("Article 14 of Labor Law", log)

    assert cleaned == "Article 14 of Labor Law"


def test_clean_line_handles_mixed_arabic_english():
    log = Counter()

    cleaned = clean_line("المادة 14 من Law No. 14", log)

    assert "المادة" in cleaned
    assert "Law No." in cleaned
    assert "14" in cleaned


def test_clean_line_handles_legal_references():
    log = Counter()

    cleaned = clean_line("القانون رقم 148 لسنة 2019", log)

    assert "148" in cleaned
    assert "2019" in cleaned


def test_clean_line_handles_percentage():
    log = Counter()

    cleaned = clean_line("نسبة 25%", log)

    assert "25" in cleaned
    assert "%" in cleaned


def test_clean_line_handles_dates():
    log = Counter()

    cleaned = clean_line("2025/01/14", log)

    assert cleaned == "2025/01/14"
