
import json
from pathlib import Path


def main():
    path = Path("data/processed/articles.jsonl")

    records = []

    with path.open("r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            record = json.loads(line)
            records.append(record)

    numbers = [r["article_number"] for r in records]

    assert len(records) == 298, f"Expected 298, got {len(records)}"
    assert numbers == list(range(1, 299)), "Article sequence is incorrect"

    required_fields = {
        "article_number",
        "page_start",
        "page_end",
        "printed_page_start",
        "printed_page_end",
        "hierarchy",
        "display_text",
    }

    for line_number, record in enumerate(records, start=1):
        assert required_fields.issubset(record.keys()), (
            f"Missing fields in line {line_number}"
        )
        assert record["display_text"].strip(), (
            f"Empty article in line {line_number}"
        )
        assert record["page_start"] <= record["page_end"]

    print("JSONL VALIDATION PASSED")
    print(f"Total articles: {len(records)}")
    print(f"First article: {numbers[0]}")
    print(f"Last article: {numbers[-1]}")
    print("All records contain required fields.")
    print("All article texts are non-empty.")


if __name__ == "__main__":
    main()
