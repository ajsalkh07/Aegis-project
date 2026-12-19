
from pathlib import Path
import json

DATASET_DIR = Path("aegis-dataset/aegis-dataset")
OUTPUT_DIR = Path("outputs")


def extract_json(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    return {
        "filename": file_path.name,
        "source_path": str(file_path),
        "data": data
    }


def extract_all_json():
    OUTPUT_DIR.mkdir(exist_ok=True)

    results = []
    files = list(DATASET_DIR.rglob("*.json"))

    for file_path in files:
        print("Extracting:", file_path.name)
        results.append(extract_json(file_path))

    output_file = OUTPUT_DIR / "extracted_json.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nJSON extraction completed!")
    print("Files extracted:", len(results))
    print("Saved to:", output_file)


if __name__ == "__main__":
    extract_all_json()
