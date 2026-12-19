from pptx import Presentation
from pathlib import Path
import json

DATASET_DIR = Path("aegis-dataset/aegis-dataset")
OUTPUT_DIR = Path("outputs")


def extract_pptx(file_path):
    presentation = Presentation(file_path)
    extracted_slides = []

    for slide_number, slide in enumerate(presentation.slides, start=1):
        slide_content = []

        for shape in slide.shapes:
            if shape.has_text_frame:
                text = shape.text.strip()

                if text:
                    slide_content.append(text)

            if shape.has_table:
                for row in shape.table.rows:
                    values = [
                        cell.text.strip()
                        for cell in row.cells
                    ]
                    slide_content.append(values)

        extracted_slides.append({
            "slide_number": slide_number,
            "content": slide_content
        })

    return {
        "filename": file_path.name,
        "source_path": str(file_path),
        "slides": extracted_slides
    }


def extract_all_pptx():
    OUTPUT_DIR.mkdir(exist_ok=True)

    results = []
    files = list(DATASET_DIR.rglob("*.pptx"))

    for file_path in files:
        print("Extracting:", file_path.name)
        results.append(extract_pptx(file_path))

    output_file = OUTPUT_DIR / "extracted_pptx.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nPowerPoint extraction completed!")
    print("Files extracted:", len(results))
    print("Saved to:", output_file)


if __name__ == "__main__":
    extract_all_pptx()
