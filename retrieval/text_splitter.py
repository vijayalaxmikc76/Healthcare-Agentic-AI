
from retrieval.document_loader import load_documents


def split_text_into_chunks(
    documents,
    chunk_size=180,
    overlap=40
):
    """
    Divide document content into smaller overlapping chunks.

    chunk_size: Maximum words in each chunk.
    overlap: Number of words repeated between consecutive chunks.
    """

    if chunk_size <= 0:
        raise ValueError("Chunk size must be positive.")

    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("Overlap must be between 0 and chunk_size.")

    all_chunks = []

    for document in documents:

        words = document["content"].split()

        start = 0
        chunk_index = 0

        while start < len(words):

            end = min(start + chunk_size, len(words))

            chunk_text = " ".join(words[start:end])

            if chunk_text.strip():

                chunk = {
                    "chunk_id": (
                        f"{document['source_file']}_{chunk_index}"
                    ),
                    "chunk_index": chunk_index,
                    "content": chunk_text,
                    "title": document["title"],
                    "source_file": document["source_file"],
                    "source_url": document["source_url"],
                    "page": document["page"],
                    "format": document["format"]
                }

                all_chunks.append(chunk)

            chunk_index += 1

            if end == len(words):
                break

            start = end - overlap

    return all_chunks


if __name__ == "__main__":

    documents = load_documents()

    chunks = split_text_into_chunks(documents)

    print("\n========== TEXT CHUNKING ==========")

    print("Documents loaded:", len(documents))
    print("Total chunks created:", len(chunks))

    for chunk in chunks[:3]:

        print("\nChunk ID:", chunk["chunk_id"])
        print("Source:", chunk["source_file"])
        print("Content:")
        print(chunk["content"][:300])

    print("\nText chunking completed!")
