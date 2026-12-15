import json

input_file = open("data/processed/cleaned_pages.json", "r", encoding="utf-8")

all_pages = json.load(input_file)

input_file.close()


all_chunks = []
chunk_size = 50
overlap = 10

for page_data in all_pages:
    text = page_data["text"]
    words = text.split()

    for i in range(0, len(words), chunk_size - overlap):
        chunk_words = words[i:i + chunk_size]
        chunk_text = " ".join(chunk_words)

        chunk = {
            "source": page_data["source"],
            "filename": page_data["filename"],
            "page_number": page_data["page_number"],
            "text": chunk_text
        }

        all_chunks.append(chunk)
        if i + chunk_size >= len(words):
            break

print("Total pages:", len(all_pages))
print("Total chunks:", len(all_chunks))
print("First chunk:", all_chunks[0]["text"])
print("Words in first chunk:", len(all_chunks[0]["text"].split()))

chunk_lengths = [len(chunk["text"].split()) for chunk in all_chunks]

print("Smallest chunk:", min(chunk_lengths))
print("Largest chunk:", max(chunk_lengths))
print("Average chunk size:", sum(chunk_lengths) / len(chunk_lengths))

smallest_chunk = min(all_chunks, key=lambda chunk: len(chunk["text"].split()))

print("Filename:", smallest_chunk["filename"])
print("Page number:", smallest_chunk["page_number"])
print("Text:", repr(smallest_chunk["text"]))

for page_data in all_pages:
    if page_data["filename"] == smallest_chunk["filename"] and page_data["page_number"] == smallest_chunk["page_number"]:
        print(page_data["text"])

chunks_file = f"data/processed/chunks_{chunk_size}_{overlap}.json"
output_file = open(chunks_file, "w", encoding="utf-8")

json.dump(all_chunks, output_file, ensure_ascii=False, indent=4)

output_file.close()

print("Chunks saved to:", chunks_file)

check_file = open(chunks_file, "r", encoding="utf-8")

saved_chunks = json.load(check_file)

check_file.close()

