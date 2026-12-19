import pymupdf
import json
from pathlib import Path

# Dataset and output locations
DATASET_DIR = Path("aegis-dataset/aegis-dataset")
OUTPUT_DIR = Path("outputs")

def extract_pdf(pdf_path):

    extracted_pages = []

    document = pymupdf.open(pdf_path)

    for page_number, page in enumerate(document, start=1):

        page_text = page.get_text("text")

        extracted_pages.append({
            "filename": pdf_path.name,
            "source_path": str(pdf_path),
            "page_number": page_number,
            "text": page_text.strip()
        })

    document.close()

    return extracted_pages


def extract_all_pdfs():

    OUTPUT_DIR.mkdir(exist_ok=True)

    all_pages = []

    pdf_files = list(DATASET_DIR.rglob("*.pdf"))

    for pdf_path in pdf_files:

        print("Extracting:", pdf_path.name)

        pages = extract_pdf(pdf_path)
        all_pages.extend(pages)

    output_file = OUTPUT_DIR / "extracted_pdfs.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(all_pages, file, indent=4, ensure_ascii=False)

    print("\nPDF extraction completed!")
    print("PDF files:", len(pdf_files))
    print("Pages extracted:", len(all_pages))
    print("Saved to:", output_file)


if __name__ == "__main__":
    extract_all_pdfs()
