import pymupdf
import pytesseract
from PIL import Image
from pathlib import Path
import io
import json

DATASET_DIR = Path("aegis-dataset/aegis-dataset")
OUTPUT_DIR = Path("outputs")


def extract_scanned_pdf(file_path):
    document = pymupdf.open(file_path)
    pages = []

    for page_number, page in enumerate(document, start=1):
        pix = page.get_pixmap(dpi=300)

        image = Image.open(
            io.BytesIO(pix.tobytes("png"))
        )

        text = pytesseract.image_to_string(image)

        pages.append({
            "page_number": page_number,
            "extracted_text": text.strip()
        })

    document.close()

    return {
        "filename": file_path.name,
        "source_path": str(file_path),
        "extraction_method": "OCR",
        "pages": pages
    }


def main():
    OUTPUT_DIR.mkdir(exist_ok=True)

    matches = list(DATASET_DIR.rglob("scanned_appendix_calibration.pdf"))

    if not matches:
        print("PDF not found anywhere in dataset!")
        return

    file_path = matches[0]
    print("Found PDF:", file_path)

    if not file_path.exists():
        print("PDF not found:", file_path)
        return

    result = extract_scanned_pdf(file_path)

    output_file = OUTPUT_DIR / "scanned_calibration_ocr.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(result, file, indent=4, ensure_ascii=False)

    print("Scanned PDF OCR completed!")
    print("Saved to:", output_file)


if __name__ == "__main__":
    main()
