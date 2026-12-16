# LexRAG — Project Progress Report

**Project:** LexRAG — Egyptian Legal RAG Intelligence Platform  
**Report Version:** 0.1  
**Last Updated:** December 11, 2026  
**Current Phase:** Phase 0 — Planning & Document QA  
**Project Status:** In Progress

---

## 1. Project Overview

LexRAG is a local-first Retrieval-Augmented Generation (RAG) portfolio project focused on Egyptian Labor Law (Law No. 14 of 2025).

The project aims to provide three core capabilities:

1. **Ask the Law:** Answer questions using the official Egyptian Labor Law with relevant citations.
2. **Chat with My Contract:** Allow users to upload private employment contracts and ask questions about their contents.
3. **Review My Contract:** Analyze employment contract clauses against the labor law and identify potential conflicts or concerns.

The project is designed for local execution with zero hosting costs and no dependency on paid cloud APIs.

---

## 2. Current Technology Stack

| Component | Technology |
|---|---|
| Programming Language | Python 3.11 |
| PDF Processing | PyMuPDF |
| Backend | FastAPI (planned) |
| User Interface | Streamlit (planned) |
| Database | SQLite + FTS5 (planned) |
| Vector Search | NumPy (planned) |
| Embeddings | Sentence Transformers (planned) |
| Local LLM | Ollama (planned) |
| Testing | pytest (planned) |

The implementation stack is provisional and may be refined as development progresses.

---

## 3. Development Environment

- Operating System: Windows
- IDE: Visual Studio Code
- Python Version: 3.11.0
- Project Directory: `D:\lexRAG`
- Virtual Environment: `.venv`
- PyMuPDF installed and tested successfully.

### Current Project Structure

```text
LexRAG/
├── data/
│   ├── raw/
│   └── processed/
├── scripts/
│   ├── __init__.py
│   ├── geom.py
│   └── pipeline.py
├── tests/
├── requirements.txt
└── PROJECT_PROGRESS.md
```

---

## 4. Phase 0 — Planning & Document QA

### 4.1 Source Document

The initial knowledge source is the Egyptian Labor Law No. 14 of 2025 PDF.

Document characteristics:

- PDF pages: 110
- Embedded text layer: Available
- OCR requirement: Not required according to initial QA
- Labor Code articles: 298
- PDF producer: doPDF 7.2

### 4.2 PDF Extraction Issues Identified

Initial QA identified several extraction problems:

- Arabic Presentation Forms in the extracted text.
- Private Use Area (PUA) characters representing Arabic diacritics.
- Incorrect reading order caused by PDF text-stream ordering.
- Unwanted spaces between Arabic characters.
- Arabic-Indic digit ordering issues.
- Repeated page headers.
- Additional trailing data after the final PDF EOF marker.
- Document hierarchy headings that must be handled separately from article content.

### 4.3 Extraction Strategy

A geometry-based extraction approach was selected.

The pipeline separates:

- **RAW layer:** Original extracted text, preserved without modification.
- **CLEANED layer:** Text reconstructed and normalized for readability and downstream processing.

The original PDF is preserved. Trailing bytes after the final `%%EOF` marker are excluded only from the in-memory PDF stream.

---

## 5. Implementation Progress

### Task 1 — Local Environment Setup

**Status:** Completed

- Created the project directory.
- Created and activated a Python virtual environment.
- Installed PyMuPDF.
- Verified that PDF documents can be opened and inspected.
- Tested extraction using PyMuPDF `rawdict`.

### Task 2 — Extraction Helper Module

**Status:** Completed — Initial Version

Created `scripts/geom.py`.

Implemented:

- Arabic combining-mark detection using Unicode categories.
- Initial mapping for identified PUA characters:
  - U+E821 → Damma
  - U+E823 → Fathatan
  - U+E825 → Shadda

### Task 3 — PDF Opening and Validation

**Status:** Completed

Implemented `open_pdf()` in `scripts/pipeline.py`.

Features:

- Validates the PDF signature.
- Locates the final `%%EOF` marker using `rfind()`.
- Excludes trailing bytes from the in-memory PDF stream.
- Calculates SHA256 using the untouched original file.
- Preserves the original PDF.

**Test Results:**

| Check | Result |
|---|---|
| PDF opened successfully | PASS |
| Pages detected | 110 |
| SHA256 | `c5ee0aa8c133da2d28def91bf672a545f2fa7955dae9dab5ed82222d690d9ea6` |
| Trailing bytes | 445,775 |

### Task 4 — Geometry-Based Text Reconstruction

**Status:** Initial implementation completed

Implemented:

- Character-level extraction using `rawdict`.
- Character positioning using bounding boxes.
- Line reconstruction based on vertical coordinates.
- Right-to-left character ordering.
- Reattachment of combining marks.
- Removal of selected unwanted spaces.

A sample from the first article page was successfully reconstructed.

### Task 5 — Arabic Text Cleaning

**Status:** Initial implementation completed

Implemented:

- Mapping of identified Arabic PUA diacritics.
- Handling of Arabic Presentation Forms-B diacritics.
- Unicode NFKC normalization.
- Digit-run reversal and conversion to ASCII digits.
- Bracket normalization.
- Whitespace normalization.

A sample page was successfully cleaned and rendered correctly when inspected in a UTF-8 text file.

**Note:** The Windows terminal displays Arabic incorrectly, while the generated text file displays it correctly. This is currently considered a terminal rendering issue, not an extraction failure.

---

## 6. Validation Results

### Test 1 — Arabic Letter Integrity (Single Page)

**Status:** PASS

A comparison was performed between the raw text after NFKC normalization and the cleaned text.

| Metric | Result |
|---|---:|
| Raw Arabic letters | 812 |
| Cleaned Arabic letters | 812 |
| Same letter multiset | True |

### Test 2 — Full Document Arabic Letter Integrity

**Status:** PASS

The test was expanded to all 110 PDF pages.

The comparison excludes repeated page headers from both sides.

| Metric | Result |
|---|---:|
| PDF pages | 110 |
| Raw Arabic letters | 118,246 |
| Cleaned Arabic letters | 118,246 |
| Missing letters | 0 |
| Added letters | 0 |
| Same letter multiset | True |

### Test 3 — Article Detection and Sequence Validation

**Status:** PASS

A heading detection test was implemented to identify article headings matching the pattern:

`مادة (رقم)`

Results:

| Metric | Result |
|---|---:|
| Expected articles | 298 |
| Articles detected | 298 |
| Unique articles | 298 |
| Missing articles | 0 |
| Duplicate articles | 0 |
| Correct sequence | True |

The detected sequence starts at Article 1 and ends at Article 298.

---

## 7. Current Limitations and Pending Validation

Passing the current tests does not establish complete extraction accuracy.

The following checks remain:

- Visual comparison of cleaned text against the original PDF.
- Verification of word order and punctuation.
- Verification of article numbers, brackets, and digit ordering.
- Separation of Books, Parts, Branches, and Chapters from article bodies.
- Validation of article boundaries and complete article contents.
- Human review of selected articles.
- Creation of structured article-level output.

---

## 8. Next Development Task

**Next Task:** Visual and textual validation of extracted content.

Planned activities:

1. Select articles from different sections of the PDF.
2. Compare cleaned extraction against the original PDF visually.
3. Inspect Arabic word ordering and punctuation.
4. Investigate any discrepancies.
5. Record the validation results before proceeding to article-level structuring.

---

## 9. Development Principles

- Keep the project local-first and free to run.
- Preserve original source documents.
- Separate raw extraction from cleaned text.
- Validate every major processing stage.
- Avoid unnecessary infrastructure and dependencies.
- Keep implementation simple, understandable, and testable.
- Never treat retrieved contract text as legal authority.
- Distinguish potential legal conflicts from general employee-friendly observations.
- Require source-grounded answers and citations.


### Visual Validation — 2026-12-11

**Status: 3/3 sampled articles visually validated against the source PDF.**

- Article 1: visually confirmed; definitions 1–38 are correctly extracted.
- Article 116: visually confirmed; the article text is correct. The following Chapter 4 heading was included by the current inspection logic, but it is a separate structural heading and not part of Article 116.
- Article 298: visually confirmed; extracted text matches the source.

**Known issue:**
- Structural headings (Books, Parts, Branches, Chapters) must be identified and stored separately from article bodies before chunking.
- Do not treat structural headings as article text or silently discard them; preserve them as document hierarchy metadata.

**Next step:** Implement and test structural heading detection and article-boundary separation.
---


## 2026-12-11 — Pipeline Refactoring & Validation

### Objective
Refactor `scripts/pipeline.py` into a cleaner, modular structure while preserving the validated PDF extraction behavior.

### Implementation
- Reorganized the pipeline into separate functions for:
  - PDF loading and metadata extraction.
  - Geometry-based text extraction.
  - Arabic text cleaning and normalization.
  - Document line collection.
  - Structural heading and article event detection.
  - Article extraction and hierarchy assignment.
  - Final validation.
- Added a `run_pipeline()` entry point.
- Ensured the PDF resource is closed using `finally`.
- Preserved the original PDF bytes and in-memory trailing-data handling.

### Validation Results

| Check | Result |
|---|---:|
| PDF pages | 110 |
| Trailing bytes | 445,775 |
| SHA256 | `c5ee0aa8c133da2d28def91bf672a545f2fa7955dae9dab5ed82222d690d9ea6` |
| Total events | 338 |
| Articles extracted | 298 |
| Unique articles | 298 |
| Correct article sequence | True |
| Empty articles | 0 |
| Invalid page ranges | 0 |
| Articles missing Book | 0 |
| Shortest article | 59 characters |
| Longest article | 6,895 characters |

### Selected Article Validation
Successfully checked article boundaries and hierarchy for:
- Article 1: Pages 5–10.
- Article 2: Page 10.
- Article 116: Correctly assigned to the Wages chapter.
- Article 117: Correctly assigned to the Working Hours and Rest Periods chapter.
- Article 213: Correctly assigned to Branch 1.
- Article 242: Correctly assigned directly to Book 4.
- Article 246: Correctly assigned to Part 1 of Book 4.
- Article 298: Correctly assigned to the Penalties part of Book 5.

### Cleaning Log
- Spurious spaces removed: 853
- PUA characters mapped: 369
- Digit runs reversed: 854
- Presentation-form diacritics mapped: 200

### Status
**Refactoring validation passed.**

The extraction pipeline successfully preserves the previously validated results after refactoring.

Note: Automated regression tests have not yet been implemented. The full raw-versus-cleaned Arabic character integrity check also needs to be incorporated into the test suite.

### Next Step
Create automated regression tests using `pytest` to protect article extraction, ordering, hierarchy, article boundaries, and Arabic character integrity.


## 2026-12-11 — Pipeline Automated Testing

### Objective
Add automated regression tests for the Egyptian Labor Law PDF extraction pipeline.

### Implementation
- Configured pytest in the project virtual environment.
- Added module-scoped fixture to avoid repeated pipeline execution.
- Added tests for article count, uniqueness, sequence, and page ranges.
- Added hierarchy validation tests.
- Separated raw extracted lines from cleaned display text.
- Added tests for Arabic Unicode normalization, PUA mapping, digit reversal, parentheses, and tatweel preservation.

### Test Results
- Python: 3.11.0
- pytest: 9.2.0
- Total tests: 15
- Passed: 15
- Failed: 0

### Status
All 15 automated tests passed.

Note: These tests validate structural properties and selected cleaning transformations. Full source-to-cleaned content integrity and visual verification remain separate QA requirements.

### Next Step
Add regression tests using real extracted legal text, especially Arabic/English mixed content, dates, legal references, and numeric sequences.


## 2026-12-11 — PDF Extraction & Cleaning QA Completed

### Objective
Validate the extraction and cleaning pipeline for Egyptian Labor Law No. 14 of 2025 before starting document chunking and indexing.

### Completed Work
- Implemented a geometry-based PDF extraction pipeline using PyMuPDF.
- Preserved separate raw and cleaned text layers.
- Added Arabic text normalization, including presentation forms and known private-use diacritics.
- Corrected digit handling so Arabic/Persian digit runs are processed without reversing English ASCII numbers.
- Preserved tatweel in display text.
- Extracted all 298 Labor Code articles with their page ranges and structural hierarchy.
- Added validation for article numbering, sequence, empty articles, page ranges, and hierarchy.
- Exported Article 1 to a UTF-8 TXT file for visual inspection.

### Validation Results
- Articles detected: **298 / 298**
- Unique article numbers: **298**
- Correct article sequence: **Passed**
- Empty articles: **0**
- Invalid page ranges: **0**
- Missing Book hierarchy: **0**
- Automated tests: **20 / 20 passed**
- Article 1 TXT visual inspection: **Passed**
- OCR requirement: **Not required**

### Important Findings
- The original PDF contains trailing data after its final `%%EOF`; the pipeline handles this in memory without modifying the original file.
- Default text extraction is not suitable for retrieval; the cleaned geometry-based extraction is used instead.
- Terminal rendering can make Arabic text appear corrupted even when the exported UTF-8 TXT file is correct.
- Article 1 was visually inspected in TXT and its Arabic text, spacing, and numbers appeared correct.

### Decisions
- Keep the original PDF unchanged.
- Preserve raw and cleaned text separately.
- Use the cleaned extraction layer as the input for subsequent processing.
- Preserve source wording rather than silently correcting apparent source errors.
- No OCR is needed for this law PDF.

### Status
**PDF Extraction & Cleaning QA: COMPLETED**

### Next Step
Design and implement the chunking and metadata preparation stage, preserving article numbers, PDF page ranges, and hierarchy information for retrieval and citations.

**Note:** RAG ingestion, retrieval, embeddings, and question answering have not started yet.


## 2026-12-11 — Articles JSONL Export Completed

### Objective
Export all extracted Egyptian Labor Law articles into a structured JSONL dataset.

### Implementation
- Created `scripts/export_articles.py`.
- Exported each complete article as one independent JSONL record.
- Preserved article number, PDF page range, printed page range, hierarchy, and full display text.
- Output file: `data/processed/articles.jsonl`.
- Created `scripts/validate_articles.py` for independent validation.

### Validation Results
- Total records: **298**
- First article: **1**
- Last article: **298**
- JSON parsing: **Passed**
- Article sequence: **Passed**
- Required metadata fields: **Passed**
- Non-empty article text: **Passed**
- Page range validation: **Passed**

### Status
**Article JSONL Export: COMPLETED**

### Next Step
Design the chunking strategy using the complete article records as the source dataset. Preserve article-level metadata and citation traceability in every generated chunk.

**Note:** Chunking, embeddings, indexing, and retrieval have not started.

**End of Report — Version 0.1**