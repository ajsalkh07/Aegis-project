
from pathlib import Path
import json

OUTPUT_DIR = Path("outputs")


def load_documents():
    file_path = OUTPUT_DIR / "knowledge_base.json"

    with open(file_path, "r", encoding="utf-8") as file:
        return json.load(file)



def extract_document_chunks(document):
    """
    Group searchable text by page/slide/location while
    preserving source, trust level and location metadata.
    """

    chunks = []
    grouped_text = {}

    source = document.get("filename", "Unknown source")
    trust_level = document.get("trust_level", "unknown")
    content = document.get("content", {})

    def add_text(text, location):
        text = str(text).strip()

        if not text:
            return

        key = tuple(sorted(location.items()))

        if key not in grouped_text:
            grouped_text[key] = {
                "source": source,
                "trust_level": trust_level,
                "text_parts": [],
                "location": location.copy()
            }

        grouped_text[key]["text_parts"].append(text)

    def walk(value, location=None, parent_key=None):

        if location is None:
            location = {}

        if isinstance(value, dict):

            updated_location = location.copy()

            for key in [
                "page_number",
                "slide_number",
                "sheet_name",
                "row_number"
            ]:
                if key in value:
                    updated_location[key] = value[key]

            for key, item in value.items():

                if key in [
                    "source_file",
                    "filename",
                    "source_path"
                ]:
                    continue

                walk(item, updated_location, key)

        elif isinstance(value, list):

            if parent_key == "rows":

                for index, row in enumerate(value):

                    if index == 0:
                        continue

                    if isinstance(row, list):

                        text = " | ".join(
                            str(cell)
                            for cell in row
                            if cell is not None
                        )

                        row_location = location.copy()
                        row_location["row_number"] = index + 1

                        add_text(text, row_location)

            else:

                for item in value:
                    walk(item, location, parent_key)

        elif isinstance(value, str):

            add_text(value, location)

    walk(content)

    for group in grouped_text.values():

        chunks.append({
            "source": group["source"],
            "trust_level": group["trust_level"],
            "text": "\n".join(group["text_parts"]),
            "location": group["location"]
        })

    return chunks



def get_all_document_chunks():

    documents = load_documents()
    all_chunks = []

    for document in documents:
        all_chunks.extend(
            extract_document_chunks(document)
        )

    return all_chunks


def search_documents(keywords):

    chunks = get_all_document_chunks()

    results = []

    for chunk in chunks:

        text = chunk["text"].lower()

        matched = [
            keyword
            for keyword in keywords
            if keyword.lower() in text
        ]

        if matched:

            result = chunk.copy()
            result["matched_keywords"] = matched

            results.append(result)

    return results


if __name__ == "__main__":

    results = search_documents([
        "PS-04A",
        "ECN-1042",
        "200 bar"
    ])

    print("\nDOCUMENT SEARCH RESULTS")

    for result in results:

        print("\nSource:", result["source"])
        print("Location:", result["location"])
        print("Trust:", result["trust_level"])
        print("Evidence:", result["text"][:500])
