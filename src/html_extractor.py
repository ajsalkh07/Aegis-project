
from bs4 import BeautifulSoup
from pathlib import Path
import json

DATASET_DIR = Path("aegis-dataset/aegis-dataset")
OUTPUT_DIR = Path("outputs")


def extract_html(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        soup = BeautifulSoup(file, "html.parser")

    # Remove scripts and styling
    for element in soup(["script", "style"]):
        element.decompose()

    title = soup.title.get_text(strip=True) if soup.title else ""

    text = soup.get_text(separator="\n", strip=True)

    return {
        "filename": file_path.name,
        "source_path": str(file_path),
        "title": title,
        "text": text
    }


def extract_all_html():
    OUTPUT_DIR.mkdir(exist_ok=True)

    results = []
    files = list(DATASET_DIR.rglob("*.html"))

    for file_path in files:
        print("Extracting:", file_path.name)
        results.append(extract_html(file_path))

    output_file = OUTPUT_DIR / "extracted_html.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(results, file, indent=4, ensure_ascii=False)

    print("\nHTML extraction completed!")
    print("Files extracted:", len(results))
    print("Saved to:", output_file)


if __name__ == "__main__":
    extract_all_html()
