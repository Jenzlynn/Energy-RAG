import json
from pathlib import Path
from embedding import retrieve_chunks

# Find project root
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Find evaluation questions
EVALUATION_FILE = PROJECT_ROOT / "data" / "processed" / "evaluation_questions.json"

# Load evaluation questions
with open(EVALUATION_FILE, "r", encoding="utf-8") as file:
    evaluation_data = json.load(file)

recall_scores = []
mrr_scores = []


# Evaluate retrieval
for item in evaluation_data:
    question = item["question"]
    expected_sources = item["expected_sources"]

    retrieved_chunks = retrieve_chunks(question)

    retrieved_sources = []

    for chunk in retrieved_chunks:
        retrieved_sources.append(chunk["filename"])

    print("\nQuestion:", question)
    print("Expected sources:", expected_sources)
    print("Retrieved sources:", retrieved_sources)

    # Calculate Recall@5
    found_sources = set(retrieved_sources)
    expected_sources_set = set(expected_sources)

    relevant_found = found_sources.intersection(expected_sources_set)

    recall = len(relevant_found) / len(expected_sources_set)

    print("Recall@5:", recall)

    recall_scores.append(recall)

    # Calculate reciprocal rank
    reciprocal_rank = 0

    for position, source in enumerate(retrieved_sources, start=1):
        if source in expected_sources:
            reciprocal_rank = 1 / position
            break

    print("Reciprocal rank:", reciprocal_rank)

    mrr_scores.append(reciprocal_rank)

# Calculate averages
average_recall = sum(recall_scores) / len(recall_scores)
average_mrr = sum(mrr_scores) / len(mrr_scores)

print("\n==========")
print("Average Recall@5:", average_recall)
print("MRR:", average_mrr)