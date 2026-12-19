# Aegis – Engineering Document Intelligence & QA System

## 1. Project Overview

Aegis is an AI-assisted engineering document processing and question-answering system developed for the Aegis Series-7 Hydraulic Control System.

The system processes different types of engineering documents, extracts relevant information, organises facts into a structured knowledge representation, resolves component aliases and revision-related conflicts, and answers engineering questions using retrieved evidence.

Its primary objective is to provide reliable, traceable answers while avoiding unsupported conclusions.

## 2. Key Features

- **Multi-format document ingestion:** Supports PDF, DOCX, XLSX, PPTX, HTML, JSON and image files.
- **OCR processing:** Extracts text from scanned documents and images.
- **Knowledge representation:** Organises extracted information into structured facts.
- **Entity resolution:** Identifies engineering components using aliases and alternative identifiers.
- **Revision-aware processing:** Handles differences between document and software revisions.
- **Conflict resolution:** Identifies and handles conflicting or inconsistent facts.
- **Evidence retrieval:** Retrieves relevant document passages and ranks them using trust and relevance scores.
- **Provenance tracking:** Maintains source document and location information for extracted facts.
- **Evidence-based question answering:** Produces answers with claims, supporting evidence and unknowns.
- **Abstention:** Avoids presenting unsupported information as established fact.

## 3. Project Structure

```text
Aegis-project/
│
├── evaluation/
│   └── evaluate_qa.py
│
├── src/
│   ├── pdf_extractor.py
│   ├── docx_extractor.py
│   ├── xlsx_extractor.py
│   ├── pptx_extractor.py
│   ├── html_extractor.py
│   ├── json_extractor.py
│   ├── image_extractor.py
│   ├── ocr_scanned_pdf.py
│   ├── knowledge_builder.py
│   ├── fact_extractor.py
│   ├── entity_resolver.py
│   ├── revision_resolver.py
│   ├── conflict_resolver.py
│   ├── evidence_ranker.py
│   ├── document_retriever.py
│   └── qa_engine.py
│
├── main.py
├── requirements.txt
├── README.md
└── .gitignore
```

**Note:** The original engineering dataset and generated output files are excluded from this repository. They must be supplied or generated separately before running the complete processing pipeline.

## 4. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Core development language |
| PyMuPDF | PDF text extraction |
| python-docx | Word document processing |
| openpyxl | Excel spreadsheet processing |
| python-pptx | PowerPoint extraction |
| BeautifulSoup4 | HTML parsing |
| lxml | XML and HTML processing |
| Pillow | Image processing |
| pytesseract | Optical Character Recognition |
| JSON | Intermediate knowledge and output storage |

## 5. Installation and Setup

### Prerequisites

- Python 3.13
- pip
- Tesseract OCR installed and configured for scanned-document processing.

### Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd Aegis-project
```

Replace `YOUR_REPOSITORY_URL` with the actual GitHub repository URL.

### Create a virtual environment

```bash
python -m venv venv
```

Activate it on Windows:

```cmd
venv\Scripts\activate
```

### Install dependencies

```bash
pip install -r requirements.txt
```

## 6. Document Processing

The system supports multiple engineering document formats.

Supported formats:

- PDF
- DOCX
- XLSX
- PPTX
- HTML
- JSON
- PNG
- JPG

The `main.py` module discovers supported files recursively from the configured dataset directory.

Run:

```bash
python main.py
```

This displays the discovered filenames, formats, paths and total document count.

The individual extractors handle format-specific document processing, while the knowledge builder combines extracted content into an intermediate knowledge base.

The required dataset must be available separately at the configured location.

## 7. Knowledge Processing

The system uses multiple processing stages:

1. **Document extraction** – Retrieves content from supported file formats.
2. **Knowledge building** – Organises extracted content and document metadata.
3. **Fact extraction** – Identifies structured engineering facts.
4. **Entity resolution** – Maps aliases to canonical component identifiers.
5. **Revision resolution** – Determines which facts apply to particular software revisions.
6. **Conflict resolution** – Identifies conflicting facts and handles revision-dependent differences.
7. **Evidence ranking** – Ranks retrieved information according to source trust and relevance.

Extracted information is stored in JSON outputs for traceability and further processing.

## 8. Question Answering

The QA engine accepts engineering questions and generates structured responses.

Run:

```bash
python src/qa_engine.py
```

The response contains four main sections:

### Answer
The generated answer to the engineering question.

### Claims
Structured facts supporting the answer, including entity, attribute and value.

### Evidence
Supporting document passages, including source, location, trust level and relevance score.

### Unknowns
Information that cannot be confirmed from the available evidence.

The system uses deterministic question-handling rules and evidence retrieval to support traceable responses.

## 9. Limitations

- Some engineering facts may remain unavailable because the supplied documents do not specify them.
- OCR quality can affect the accuracy of scanned-document extraction.
- Evidence ranking uses heuristic trust and relevance scores, not calibrated probabilities.
- The QA engine uses deterministic question-handling rules and is not a general-purpose engineering reasoning model.
- Complete processing requires access to the engineering dataset and generated intermediate files.

## 10. Future Improvements

- Improve semantic retrieval and question understanding.
- Expand automated extraction of graphical engineering relationships.
- Introduce more comprehensive human-reviewed evaluation.
- Improve confidence calibration and evidence quality assessment.
- Extend support for additional engineering document formats.

---

**Project:** Aegis – Engineering Document Intelligence & QA System

**Language:** Python

**Purpose:** Evidence-based engineering document question answering.
