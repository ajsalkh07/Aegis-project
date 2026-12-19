
from pathlib import Path
import json
import os

OUTPUT_DIR = Path("outputs")

INPUT_FILES = [
    "extracted_pdfs.json",
    "extracted_docx.json",
    "extracted_xlsx.json",
    "extracted_pptx.json",
    "extracted_html.json",
    "extracted_json.json",
    "extracted_images.json",
    "scanned_calibration_ocr.json"
]


def load_json(filename):
    path = OUTPUT_DIR / filename

    if not path.exists():
        print("Missing:", filename)
        return None

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def normalize_path(path):
    return os.path.normcase(
        os.path.normpath(path)
    ).replace("\\", "/").lower()


def get_trust_level(source_path, filename):
    path = source_path.lower()
    name = filename.lower()

    if "engineering_bulletins" in path:
        return "engineering_change_notice"

    if "configuration" in name:
        return "configuration_export"

    if "scans" in path:
        return "uncontrolled_scanned_copy"

    if "field" in path or "site_survey" in name:
        return "low_trust_field_notes"

    if "legacy" in name:
        return "superseded_manual"

    if "safety_data_sheet" in name:
        return "product_safety_reference"

    if "manuals" in path or "alarm_reference" in name:
        return "official_manual"

    if "extra" in path or "training" in name:
        return "training_material"

    if "reference" in path:
        return "official_reference"

    return "unclassified"


def build_knowledge_base():
    documents = {}
    
    for input_file in INPUT_FILES:

        data = load_json(input_file)

        if data is None:
            continue

        if isinstance(data, dict):
            data = [data]

        print(f"{input_file}: {len(data)} records")

        for item in data:

            filename = item.get("filename", input_file)
            source_path = item.get("source_path", "unknown")

            key = normalize_path(source_path)

            if key not in documents:
                documents[key] = {
                    "document_id": filename,
                    "filename": filename,
                    "source_path": source_path,
                    "file_type": Path(filename).suffix.lower(),
                    "trust_level": get_trust_level(
                        source_path, filename
                    ),
                    "content": {
                        "records": [],
                        "ocr_pages": []
                    }
                }

            document = documents[key]

            # Merge scanned PDF OCR into its original PDF
            if input_file == "scanned_calibration_ocr.json":

                document["content"]["ocr_pages"].extend(
                    item.get("pages", [])
                )

                document["content"]["ocr_method"] = (
                    item.get("extraction_method", "OCR")
                )

                continue

            # Preserve individual PDF pages
            if "page_number" in item:

                document["content"]["records"].append({
                    "page_number": item.get("page_number"),
                    "text": item.get("text", ""),
                    "source_file": input_file
                })

            else:

                document["content"]["records"].append({
                    "data": item,
                    "source_file": input_file
                })

    knowledge_base = list(documents.values())

    output_file = OUTPUT_DIR / "knowledge_base.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(
            knowledge_base,
            file,
            indent=4,
            ensure_ascii=False
        )

    print("\nKnowledge base created!")
    print("Unique documents indexed:", len(knowledge_base))
    print("Saved to:", output_file)


if __name__ == "__main__":
    build_knowledge_base()
