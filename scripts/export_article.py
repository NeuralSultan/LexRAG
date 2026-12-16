
from pathlib import Path

from scripts.pipeline import run_pipeline


def main():
    result = run_pipeline()

    article = next(
        article
        for article in result["articles"]
        if article["article_number"] == 1
    )

    output = Path("data/processed/article_001.txt")
    output.parent.mkdir(parents=True, exist_ok=True)

    content = (
        f"ARTICLE: {article['article_number']}\n"
        f"PAGES: {article['page_start']} - {article['page_end']}\n"
        f"LENGTH: {len(article['display_text'])}\n\n"
        f"{article['display_text']}"
    )

    output.write_text(content, encoding="utf-8-sig")

    print(f"Exported successfully: {output.resolve()}")


if __name__ == "__main__":
    main()
