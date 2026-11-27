
import re


# Common words that do not contribute much to relevance scoring
STOP_WORDS = {
    "what", "is", "are", "the", "a", "an", "of", "in",
    "on", "to", "for", "and", "or", "how", "does",
    "do", "explain", "tell", "me", "about", "with"
}


def extract_keywords(text):
    """Extract meaningful words from a question."""

    words = re.findall(r"\b[a-zA-Z]+\b", text.lower())

    return {
        word for word in words
        if word not in STOP_WORDS and len(word) > 2
    }


def select_relevant_sentences(question, evidence, max_sentences=3):
    """
    Select relevant complete sentences from retrieved evidence.

    Prioritizes question intent and removes duplicate sentences.
    """

    keywords = extract_keywords(question)
    question_lower = question.lower()

    is_definition_question = (
        "what is" in question_lower
        or "define" in question_lower
    )

    is_complication_question = (
        "complication" in question_lower
    )

    complication_terms = {
        "damage", "blood vessels", "heart",
        "eyes", "kidneys", "nerves",
        "blindness", "stroke", "amputation",
        "heart attack", "kidney failure",
        "health problems", "risk"
    }

    candidates = []

    for item in evidence:

        content = item.get("content", "")

        sentences = re.split(r"(?<=[.!?])\s+", content)

        for sentence in sentences:

            sentence = sentence.strip()

            # Ignore incomplete sentences
            if not sentence.endswith((".", "!", "?")):
                continue

            if len(sentence.split()) < 8:
                continue

            sentence_lower = sentence.lower()

            # Ignore webpage navigation text
            if any(
                phrase in sentence_lower
                for phrase in [
                    "skip to main content",
                    "reading time:",
                    "© credits"
                ]
            ):
                continue

            sentence_words = set(
                re.findall(r"\b[a-zA-Z]+\b", sentence_lower)
            )

            score = len(
                keywords.intersection(sentence_words)
            )

            # Give priority to definition sentences
            if is_definition_question:

                if re.search(
                    r"\b(?:is a|is an|is the|refers to|"
                    r"is defined as|means)\b",
                    sentence_lower
                ):
                    score += 10

                if any(
                    word in sentence_lower
                    for word in [
                        "medication", "medicine",
                        "treatment", "coverage"
                    ]
                ):
                    score -= 3

            # Give priority to complication-related sentences
            if is_complication_question:

                matching_terms = [
                    term for term in complication_terms
                    if term in sentence_lower
                ]

                score += len(matching_terms) * 4

                if any(
                    word in sentence_lower
                    for word in [
                        "coverage", "medication",
                        "treated with", "treatment coverage"
                    ]
                ):
                    score -= 5

            if score > 0:

                candidates.append({
                    "sentence": sentence,
                    "score": score,
                    "title": item.get("title", "Unknown"),
                    "source_url": item.get("source_url", "")
                })

    # Sort sentences by relevance score
    candidates.sort(
        key=lambda item: item["score"],
        reverse=True
    )

    selected = []

    for candidate in candidates:

        sentence_words = set(
            candidate["sentence"].lower().split()
        )

        is_duplicate = False

        for existing in selected:

            existing_words = set(
                existing["sentence"].lower().split()
            )

            union = sentence_words | existing_words

            if not union:
                continue

            similarity = (
                len(sentence_words & existing_words) / len(union)
            )

            if similarity >= 0.70:
                is_duplicate = True
                break

        if is_duplicate:
            continue

        selected.append(candidate)

        if len(selected) >= max_sentences:
            break

    return selected


def generate_health_education_response(
    user_query,
    verification_result
):
    """
    Generate an educational response using verified passages.
    """

    if verification_result.get("status") != "SUFFICIENT":

        return {
            "status": "NO_ANSWER",
            "answer": (
                "I could not find sufficient information "
                "in the approved healthcare documents "
                "to answer this question."
            ),
            "sources": []
        }

    evidence = verification_result.get(
        "verified_evidence", []
    )

    selected_sentences = select_relevant_sentences(
        user_query,
        evidence,
        max_sentences=3
    )

    if not selected_sentences:

        return {
            "status": "NO_ANSWER",
            "answer": (
                "Relevant information could not be extracted "
                "from the approved documents."
            ),
            "sources": []
        }

    # Combine selected sentences
    answer_parts = []

    for item in selected_sentences:
        answer_parts.append(item["sentence"])

    answer = " ".join(answer_parts)
    answer = re.sub(
    r"^\s*Overview\s+",
    "",
    answer,
    flags=re.IGNORECASE
)

    # Collect unique source URLs
    sources = []
    seen_urls = set()

    for item in selected_sentences:

        url = item["source_url"]

        if url and url not in seen_urls:

            sources.append({
                "title": item["title"],
                "url": url
            })

            seen_urls.add(url)

    return {
        "status": "SUCCESS",
        "question": user_query,
        "answer": answer,
        "sources": sources,
        "disclaimer": (
            "This assistant provides general healthcare "
            "education only. It does not diagnose conditions, "
            "interpret personal medical information, or "
            "recommend medicines or treatments. Consult a "
            "qualified healthcare professional for personal "
            "health concerns."
        )
    }


if __name__ == "__main__":

    from agents.safety_agent import check_safety
    from agents.retrieval_agent import retrieve_health_information
    from agents.evidence_agent import verify_evidence

    # Test question
    question = "What is diabetes?"

    print("\n========== HEALTH EDUCATION AGENT ==========")

    # Agent 1: Safety check
    safety_result = check_safety(question)

    print("Safety status:", safety_result["status"])

    if safety_result["status"] != "SAFE":

        print("\nRequest escalated:")
        print(safety_result["message"])

    else:

        # Agent 2: Document retrieval
        retrieval_result = retrieve_health_information(
            question,
            safety_result,
            top_k=3
        )

        print("Retrieval status:", retrieval_result["status"])

        # Agent 3: Evidence verification
        verification_result = verify_evidence(retrieval_result)

        print("Verification status:", verification_result["status"])

        # Agent 4: Health education
        education_result = generate_health_education_response(
            question,
            verification_result
        )

        print("\n========== FINAL EDUCATIONAL RESPONSE ==========")

        print("Status:", education_result["status"])

        print("\nQuestion:")
        print(question)

        print("\nAnswer:")
        print(education_result["answer"])

        print("\nSources:")

        for source in education_result.get("sources", []):

            print("Title:", source["title"])
            print("URL:", source["url"])

        if education_result.get("disclaimer"):

            print("\nDisclaimer:")
            print(education_result["disclaimer"])

    print("\nHealth Education Agent execution completed!")
