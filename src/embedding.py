import json
from pathlib import Path
import numpy as np

from sentence_transformers import SentenceTransformer, util

# Find projektets rodmappe
PROJECT_ROOT = Path(__file__).resolve().parent.parent

# Find vores gemte chunks
CHUNK_SIZE = 50
OVERLAP = 10

CHUNKS_FILE = PROJECT_ROOT / "data" / "processed" / f"chunks_{CHUNK_SIZE}_{OVERLAP}.json"
EMBEDDINGS_FILE = PROJECT_ROOT / "data" / "processed" / f"embeddings_{CHUNK_SIZE}_{OVERLAP}.npy"


# Indlæs embedding-modellen
model = SentenceTransformer(
    "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
)

# Indlæs chunks fra JSON-filen
with open(CHUNKS_FILE, "r", encoding="utf-8") as file:
    all_chunks = json.load(file)

# Indlæs de gemte embeddings
# Hvis embeddings allerede findes: indlæs dem
# Ellers: beregn dem og gem dem
if EMBEDDINGS_FILE.exists():
    saved_embeddings = np.load(EMBEDDINGS_FILE)
else:
    chunk_texts = [chunk["text"] for chunk in all_chunks]
    saved_embeddings = model.encode(chunk_texts)
    np.save(EMBEDDINGS_FILE, saved_embeddings)

def retrieve_chunks(query, top_k=5):

    # Convert the query into an embedding
    query_embedding = model.encode(query)

    # Compare the query with all document embeddings
    similarities = util.cos_sim(query_embedding, saved_embeddings)[0]

    # Find the most similar chunks
    top_indices = similarities.argsort(descending=True)[:top_k]

    # Collect the matching chunks
    retrieved_chunks = []

    for index in top_indices:
        chunk_index = int(index)
        matching_chunk = all_chunks[chunk_index]

        retrieved_chunks.append(matching_chunk)

    return retrieved_chunks

