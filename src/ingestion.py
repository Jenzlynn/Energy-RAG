import pymupdf
import json
from pathlib import Path

RAW_DATA_DIR = Path("data/raw")

pdf_files = []

for file in RAW_DATA_DIR.rglob("*.pdf"):
    pdf_files.append(file)

all_pages = []

for file in pdf_files:
    document = pymupdf.open(file)

    source = file.parent.name
    filename = file.name

    for page in document:
        text = page.get_text()
        page_number = page.number + 1

        page_data = {
            "source": source,
            "filename": filename,
            "page_number": page_number,
            "text": text
        }

        all_pages.append(page_data)

document.close()

print(len(all_pages))

empty_pages = 0

for page_data in all_pages:
    if page_data["text"].strip() == "":
        empty_pages = empty_pages + 1

print("Empty pages:", empty_pages)

output_file = open("data/processed/pages.json", "w", encoding="utf-8")

json.dump(all_pages, output_file, ensure_ascii=False, indent=4)

output_file.close()