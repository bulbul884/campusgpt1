import os
import pickle
import numpy as np
import faiss

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FAISS_PATH = os.path.join(BASE_DIR, "db", "faiss_index")

os.makedirs(FAISS_PATH, exist_ok=True)

INDEX_FILE = os.path.join(FAISS_PATH, "index.faiss")
CHUNKS_FILE = os.path.join(FAISS_PATH, "chunks.pkl")


def store_vectors(chunks, embeddings):

    embeddings = np.array(embeddings).astype("float32")

    dimension = embeddings.shape[1]

    # Existing index load karo
    if os.path.exists(INDEX_FILE):

        index = faiss.read_index(INDEX_FILE)

        with open(CHUNKS_FILE, "rb") as f:
            existing_chunks = pickle.load(f)

    else:

        index = faiss.IndexFlatL2(dimension)
        existing_chunks = []

    # Naye embeddings add karo
    index.add(embeddings)

    # Purane + naye chunks
    all_chunks = existing_chunks + chunks

    # Save
    faiss.write_index(index, INDEX_FILE)

    with open(CHUNKS_FILE, "wb") as f:
        pickle.dump(all_chunks, f)


def search_vectors(query_embedding, top_k=3):

    if not os.path.exists(INDEX_FILE):
        return []

    index = faiss.read_index(INDEX_FILE)

    with open(CHUNKS_FILE, "rb") as f:
        chunks = pickle.load(f)

    query_embedding = np.array(query_embedding).astype("float32")

    distances, indices = index.search(query_embedding, top_k)

    results = []

    for idx in indices[0]:
        if idx < len(chunks):
            results.append(chunks[idx])

    return results
 