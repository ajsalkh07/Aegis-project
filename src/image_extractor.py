from pathlib import Path
from PIL import Image
import pytesseract
import json

DATASET_DIR = Path("aegis-dataset/aegis-dataset")
OUTPUT_DIR = Path("outputs")

IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp", ".tiff"}


def extract_image(file_path):
    image = Image.open(file_path)

    try:
        extracted_text = pytesseract.image_to_string(image)
        ocr_status = "success"
    except Exception as error:
        extracted_text = ""
        ocr_status = str(error)

    return {
        "filename": file_path.name,
        "source_path": str(file_path),
        "image_format": image.format,
        "image_size": list(image.size),
        "extracted_text": extracted_text.strip(),
        "ocr_status": ocr_status
    }


def extract_all_images():
    OUTPUT_DIR.mkdir(exist_ok=True)

    results = []

    files = [
        file for file in DATASET_DIR.rglob("*")
        if file.is_file() and file.suffix.lower() in IMAGE_EXTENSIONS
    ]

    for file_path in files:
        print("Processing:", file_path.name)
        results.append(extract_image(file_path))

    output_file = OUTPUT_DIR / "extracted_images.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nImage extraction completed!")
    print("Images processed:", len(results))
    print("Saved to:", output_file)


if __name__ == "__main__":
    extract_all_images()
