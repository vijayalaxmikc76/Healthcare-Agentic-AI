
from retrieval.vector_store import search_documents


def retrieve_health_information(
    user_query,
    safety_result,
    top_k=3
):
    """
    Retrieve relevant healthcare information
    only after the Safety Agent approves the question.
    """

    # Safety gate
    if safety_result.get("status") != "SAFE":

        return {
            "status": "BLOCKED",
            "message": (
                "Retrieval stopped because the Safety Agent "
                "did not approve this question."
            ),
            "results": []
        }

    print("\n[Retrieval Agent] Searching healthcare documents...")

    try:

        retrieved_documents = search_documents(
            user_query,
            top_k=top_k
        )

        if not retrieved_documents:

            return {
                "status": "NO_RESULTS",
                "message": "No relevant documents were found.",
                "results": []
            }

        results = []

        for document in retrieved_documents:

            results.append({
                "title": document["title"],
                "source_file": document["source_file"],
                "source_url": document["source_url"],
                "page": document["page"],
                "content": document["content"],
                "similarity_score": document["similarity_score"]
            })

        return {
            "status": "SUCCESS",
            "query": user_query,
            "total_results": len(results),
            "results": results
        }

    except FileNotFoundError as error:

        return {
            "status": "ERROR",
            "message": str(error),
            "results": []
        }


if __name__ == "__main__":

    from agents.safety_agent import check_safety

    question = "What is diabetes?"

    print("\n========== RETRIEVAL AGENT ==========")

    # Agent 1 processes the question
    safety_result = check_safety(question)

    print("Safety status:", safety_result["status"])

    # Agent 2 receives Agent 1's output
    retrieval_result = retrieve_health_information(
        question,
        safety_result,
        top_k=3
    )

    print("\nRetrieval status:", retrieval_result["status"])

    for index, result in enumerate(
        retrieval_result.get("results", []),
        start=1
    ):

        print(f"\nResult {index}")
        print("Title:", result["title"])
        print("Source:", result["source_file"])
        print("URL:", result["source_url"])
        print("Similarity:", round(result["similarity_score"], 4))
        print("Content:", result["content"][:300])

    print("\nRetrieval Agent execution completed!")
