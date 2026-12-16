
import json
from pathlib import Path

from scripts.pipeline import run_pipeline


def main():
    result = run_pipeline()
    articles = result["articles"]

    output_path = Path("data/processed/articles.jsonl")
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with output_path.open("w", encoding="utf-8") as file:
        for article in articles:
            record = {
                "article_number": article["article_number"],
                "page_start": article["page_start"],
                "page_end": article["page_end"],
                "printed_page_start": article["page_start"] + 1,
                "printed_page_end": article["page_end"] + 1,
                "hierarchy": article["hierarchy"],
                "display_text": article["display_text"],
            }

            file.write(
                json.dumps(record, ensure_ascii=False) + "\n"
            )

    print(f"Exported {len(articles)} articles.")
    print(f"Output: {output_path.resolve()}")


if __name__ == "__main__":
    main()
