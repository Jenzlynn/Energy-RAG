import json

input_file = open("data/processed/pages.json", "r", encoding="utf-8")

all_pages = json.load(input_file)

input_file.close()


total_chars_before = 0
total_chars_after = 0

for page_data in all_pages:
    text = page_data["text"]

    total_chars_before = total_chars_before + len(text)

    text = text.replace("TYNDP24-\ngrundlag", "TYNDP24-grundlag")

    text = text.replace("-\n", "")

    words = text.split()

    cleaned_text = " ".join(words)

    cleaned_text = cleaned_text.replace("\uf0b7", "•")

    total_chars_after = total_chars_after + len(cleaned_text)

    page_data["text"] = cleaned_text


print("Total pages:", len(all_pages))
print("Characters before:", total_chars_before)
print("Characters after:", total_chars_after)
print("Characters removed:", total_chars_before - total_chars_after)

output_file = open("data/processed/cleaned_pages.json", "w", encoding="utf-8")
json.dump(all_pages, output_file, ensure_ascii=False, indent=4)
output_file.close()