
from openpyxl import load_workbook
from pathlib import Path
import json

DATASET_DIR = Path("aegis-dataset/aegis-dataset")
OUTPUT_DIR = Path("outputs")


def extract_xlsx(file_path):

    workbook = load_workbook(
        file_path,
        data_only=True
    )

    extracted_sheets = []

    for sheet in workbook.worksheets:

        rows = []

        for row in sheet.iter_rows(values_only=True):

            row_data = list(row)

            # Convert values into JSON-compatible data
            row_data = [
                str(value) if value is not None else None
                for value in row_data
            ]

            if any(value is not None for value in row_data):
                rows.append(row_data)

        extracted_sheets.append({
            "sheet_name": sheet.title,
            "rows": rows
        })

    workbook.close()

    return {
        "filename": file_path.name,
        "source_path": str(file_path),
        "sheets": extracted_sheets
    }


def extract_all_xlsx():

    OUTPUT_DIR.mkdir(exist_ok=True)

    results = []

    files = list(DATASET_DIR.rglob("*.xlsx"))

    for file_path in files:

        print("Extracting:", file_path.name)

        results.append(extract_xlsx(file_path))

    output_file = OUTPUT_DIR / "extracted_xlsx.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nExcel extraction completed!")
    print("Files extracted:", len(results))
    print("Saved to:", output_file)


if __name__ == "__main__":
    extract_all_xlsx()
