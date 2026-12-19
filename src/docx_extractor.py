from docx import Document
from pathlib import Path
import json

DATASET_DIR = Path("aegis-dataset/aegis-dataset")
OUTPUT_DIR = Path("outputs")


def extract_docx(file_path):

    document = Document(file_path)

    paragraphs = []

    for paragraph in document.paragraphs:
        text = paragraph.text.strip()

        if text:
            paragraphs.append(text)

    tables = []

    for table in document.tables:

        for row in table.rows:

            row_data = []

            for cell in row.cells:
                row_data.append(cell.text.strip())

            tables.append(row_data)

    return {
        "filename": file_path.name,
        "source_path": str(file_path),
        "paragraphs": paragraphs,
        "tables": tables
    }


def extract_all_docx():

    OUTPUT_DIR.mkdir(exist_ok=True)

    results = []

    files = list(DATASET_DIR.rglob("*.docx"))

    for file_path in files:

        print("Extracting:", file_path.name)

        results.append(extract_docx(file_path))

    output_file = OUTPUT_DIR / "extracted_docx.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nDOCX extraction completed!")
    print("Files extracted:", len(results))
    print("Saved to:", output_file)


if __name__ == "__main__":
    extract_all_docx()
