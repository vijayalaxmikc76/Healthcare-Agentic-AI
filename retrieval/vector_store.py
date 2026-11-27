
import json
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from retrieval.document_loader import load_documents
from retrieval.text_splitter import split_text_into_chunks


# Paths
PROJECT_DIR = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_DIR / "data" / "processed"

INDEX_PATH = PROCESSED_DIR / "healthcare.index"
METADATA_PATH = PROCESSED_DIR / "metadata.json"

# Embedding model
MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def build_vector_store():

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    print("Loading embedding model...")

    model = SentenceTransformer(MODEL_NAME)

    print("Loading healthcare documents...")

    documents = load_documents()

    print("Splitting documents into chunks...")

    chunks = split_text_into_chunks(documents)

    if not chunks:
        raise ValueError("No document chunks were created.")

    texts = [chunk["content"] for chunk in chunks]

    print("Generating embeddings...")

    embeddings = model.encode(
        texts,
        convert_to_numpy=True,
        normalize_embeddings=True,
        show_progress_bar=True
    )

    embeddings = np.asarray(embeddings, dtype="float32")

    # Create FAISS index using cosine similarity
    dimension = embeddings.shape[1]

    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    # Save FAISS index
    faiss.write_index(index, str(INDEX_PATH))

    # Save chunk information
    with open(METADATA_PATH, "w", encoding="utf-8") as file:
        json.dump(chunks, file, indent=4, ensure_ascii=False)

    print("\n========== VECTOR STORE ==========")
    print("Documents:", len(documents))
    print("Chunks:", len(chunks))
    print("Embedding dimensions:", dimension)
    print("Vectors stored:", index.ntotal)
    print("Index saved:", INDEX_PATH)
    print("Metadata saved:", METADATA_PATH)


def search_documents(query, top_k=3):

    if not INDEX_PATH.exists() or not METADATA_PATH.exists():
        raise FileNotFoundError(
            "Vector store not found. Build it first."
        )

    model = SentenceTransformer(MODEL_NAME)

    index = faiss.read_index(str(INDEX_PATH))

    with open(METADATA_PATH, "r", encoding="utf-8") as file:
        metadata = json.load(file)

    query_embedding = model.encode(
        [query],
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    query_embedding = np.asarray(
        query_embedding,
        dtype="float32"
    )

    scores, indices = index.search(
        query_embedding,
        min(top_k, index.ntotal)
    )

    results = []

    for score, idx in zip(scores[0], indices[0]):

        if idx == -1:
            continue

        result = metadata[idx].copy()

        result["similarity_score"] = float(score)

        results.append(result)

    return results


if __name__ == "__main__":

    build_vector_store()

    print("\nTesting semantic search...")

    results = search_documents(
        "What is diabetes?",
        top_k=3
    )

    for result in results:

        print("\nTitle:", result["title"])
        print("Source:", result["source_url"])
        print("Similarity:", result["similarity_score"])
        print("Content:", result["content"][:300])
