
def verify_evidence(retrieval_result, min_similarity=0.35):
    """
    Check whether retrieved passages contain enough
    relevant information for an educational response.

    This is a basic rule-based verification stage.
    It does not independently prove medical accuracy.
    """

    # Check retrieval status
    if retrieval_result.get("status") != "SUCCESS":
        return {
            "status": "INSUFFICIENT",
            "reason": "No successful document retrieval.",
            "verified_evidence": []
        }

    results = retrieval_result.get("results", [])

    if not results:
        return {
            "status": "INSUFFICIENT",
            "reason": "No evidence passages were retrieved.",
            "verified_evidence": []
        }

    verified_evidence = []

    for result in results:

        content = result.get("content", "").strip()
        source_url = result.get("source_url", "").strip()
        similarity = result.get("similarity_score", 0)

        # Basic evidence quality checks
        if (
            content
            and source_url
            and similarity >= min_similarity
        ):
            verified_evidence.append({
                "title": result.get("title", "Unknown"),
                "source_file": result.get("source_file", ""),
                "source_url": source_url,
                "content": content,
                "similarity_score": similarity
            })

    if not verified_evidence:
        return {
            "status": "INSUFFICIENT",
            "reason": (
                "Retrieved passages did not meet "
                "the minimum evidence requirements."
            ),
            "verified_evidence": []
        }

    return {
        "status": "SUFFICIENT",
        "reason": (
            "Relevant passages with source information "
            "were found."
        ),
        "total_verified": len(verified_evidence),
        "verified_evidence": verified_evidence
    }


if __name__ == "__main__":

    from agents.safety_agent import check_safety
    from agents.retrieval_agent import retrieve_health_information

    question = "What is diabetes?"

    print("\n========== EVIDENCE VERIFICATION AGENT ==========")

    # Agent 1: Safety check
    safety_result = check_safety(question)

    print("Safety status:", safety_result["status"])

    # Agent 2: Document retrieval
    retrieval_result = retrieve_health_information(
        question,
        safety_result,
        top_k=3
    )

    print("Retrieval status:", retrieval_result["status"])

    # Agent 3: Evidence verification
    verification_result = verify_evidence(retrieval_result)

    print("\nVerification status:", verification_result["status"])
    print("Reason:", verification_result["reason"])

    print(
        "Verified passages:",
        verification_result.get("total_verified", 0)
    )

    for index, evidence in enumerate(
        verification_result.get("verified_evidence", []),
        start=1
    ):

        print(f"\nEvidence {index}")
        print("Title:", evidence["title"])
        print("Source:", evidence["source_url"])
        print("Similarity:", round(evidence["similarity_score"], 4))
        print("Content:", evidence["content"][:250])

    print("\nEvidence verification completed!")
