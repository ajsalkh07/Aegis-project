from pathlib import Path

# Dataset location
DATASET_DIR = Path("aegis-dataset/aegis-dataset")

# Supported file formats
SUPPORTED_FORMATS = {
    ".pdf": "PDF Document",
    ".docx": "Word Document",
    ".xlsx": "Excel Spreadsheet",
    ".pptx": "PowerPoint Presentation",
    ".html": "HTML Document",
    ".json": "JSON Data",
    ".png": "PNG Image",
    ".jpg": "JPEG Image"
}


def discover_documents():
    documents = []

    for file_path in DATASET_DIR.rglob("*"):

        if file_path.is_file():

            extension = file_path.suffix.lower()

            if extension in SUPPORTED_FORMATS:

                document = {
                    "filename": file_path.name,
                    "path": str(file_path),
                    "format": SUPPORTED_FORMATS[extension],
                    "extension": extension
                }

                documents.append(document)

    return documents


def main():
    documents = discover_documents()

    print("\n========== AEGIS DOCUMENT DISCOVERY ==========\n")

    for document in documents:
        print("Filename:", document["filename"])
        print("Format:", document["format"])
        print("Path:", document["path"])
        print("-" * 45)

    print("\nTotal documents discovered:", len(documents))


if __name__ == "__main__":
    main()
