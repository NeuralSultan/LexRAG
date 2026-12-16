# LexRAG — Project Progress Report

**Last Updated:** 11 December 2026  
**Project Status:** Phase 0 — Document Processing & Preparation  
**Version:** 0.1

## 1. Project Overview

LexRAG is a local-first Arabic/English Retrieval-Augmented Generation (RAG) portfolio project focused on Egyptian Labor Law No. 14 of 2025.

The system aims to provide three core capabilities:

1. **Ask the Law:** Answer questions about Egyptian Labor Law with article-level citations.
2. **Chat with My Contract:** Allow users to upload private employment contracts and ask questions about their contents.
3. **Review My Contract:** Compare contract clauses against the labor law and identify potential conflicts, unclear terms, and employee-unfriendly conditions.

The project is intended for portfolio demonstration, not public commercial deployment.

## 2. Scope & Design Principles

- Support Arabic and English.
- Use official labor law as the legal knowledge source.
- Treat uploaded contracts as private user documents, not legal authorities.
- Provide citations and acknowledge insufficient evidence.
- Distinguish legal compliance from employee-friendly recommendations.
- Keep the project local and free to run.
- Avoid unnecessary frameworks and excessive architectural complexity.

## 3. Planned Technology Stack

The current architecture is provisional and will be finalized according to implementation:

- Python
- FastAPI
- Streamlit
- SQLite + FTS5
- NumPy
- Sentence Transformers for local embeddings
- Ollama for local LLM inference
- Pytest for automated testing

The initial retrieval design considers hybrid BM25 and dense retrieval, with Reciprocal Rank Fusion (RRF). Evaluation will determine whether additional components are necessary.

## 4. Source Document & PDF QA

**Primary source:** Egyptian Labor Law No. 14 of 2025.

The source PDF contains 110 pages and 298 labor-law articles.

The document extraction investigation identified several PDF-specific issues:

- Approximately 445 KB of trailing HTML content after the final PDF EOF marker.
- Arabic Presentation Forms-B characters.
- Private-use characters representing Arabic diacritics.
- Incorrect text ordering caused by PDF character positioning.
- Spurious spaces and reversed Arabic-Indic digit sequences.
- Repeated page headers and separate numbering systems in the issuing law and labor code.

**QA conclusion:** The document is extractable without OCR, but default PyMuPDF text extraction is unsuitable for direct retrieval.

A geometry-based extraction and cleaning pipeline was implemented to address these issues while preserving the original raw text separately from the cleaned representation.

## 5. Extraction Pipeline

The pipeline currently supports:

- PDF validation and handling of trailing data.
- Original PDF SHA256 tracking.
- Geometry-based Arabic text reconstruction.
- Arabic character normalization.
- Private-use character mapping.
- Digit-order correction and conversion.
- Parentheses correction.
- Removal of spurious spacing.
- Structural heading detection.
- Book, Part, Chapter, and Branch hierarchy assignment.
- Article boundary detection and extraction.
- Separation of raw and cleaned text.

The pipeline successfully detected all 298 articles in their correct sequence.

## 6. Validation Results

Latest successful pipeline validation:

| Check | Result |
|---|---:|
| Total articles detected | 298 |
| Unique articles | 298 |
| Correct article sequence | Yes |
| Empty articles | 0 |
| Invalid page ranges | 0 |
| Missing Book hierarchy | 0 |
| Automated tests | 20/20 passed |

Hierarchy levels are optional depending on the legal document structure. Articles 242–245 correctly belong directly under Book Four without a Part heading.

Article 1 was also exported for UTF-8 text inspection and visually checked.

## 7. Structured Article Export

The extracted articles were exported to:

`data/processed/articles.jsonl`

Each JSONL record contains:

- `article_number`
- `page_start`
- `page_end`
- `printed_page_start`
- `printed_page_end`
- `hierarchy`
- `display_text`

The export contains 298 records, one per article.

A separate validation script confirmed:

- Exactly 298 records.
- Correct sequence from Article 1 to Article 298.
- All required fields are present.
- No empty article texts.
- Valid page ranges.

**Important design decision:** `articles.jsonl` represents the complete extracted legal articles. A separate `chunks.jsonl` will be generated later for retrieval and indexing.

## 8. Current Project Structure

```text
LexRAG/
├── data/
│   ├── raw/
│   └── processed/
│       └── articles.jsonl
├── scripts/
│   ├── __init__.py
│   ├── geom.py
│   ├── pipeline.py
│   ├── export_articles.py
│   └── validate_articles.py
├── tests/
├── requirements.txt
└── PROJECT_PROGRESS.md
```

## 9. Current Limitations

- Article-level extraction is complete, but chunking has not started.
- Embeddings and vector indexing are not implemented.
- Retrieval and RAG generation are not implemented.
- Contract upload, chat, and review functionality are not implemented.
- The final application interface and architecture remain planned.

## 10. Next Development Task

**Design and implement the legal document chunking strategy.**

The next stage will focus on:

1. Defining chunk boundaries while preserving legal meaning.
2. Handling long articles, particularly Article 1.
3. Preserving article numbers, hierarchy, and page metadata.
4. Generating `chunks.jsonl`.
5. Validating chunk integrity before proceeding to embeddings and indexing.

---

**Current Milestone:** PDF extraction, cleaning, article detection, hierarchy assignment, automated testing, and article-level JSONL export have been completed successfully.

**Current Phase:** Preparing the extracted legal corpus for chunking and retrieval.