
from agents.safety_agent import check_safety
from agents.retrieval_agent import retrieve_health_information
from agents.evidence_agent import verify_evidence
from agents.health_education_agent import (
    generate_health_education_response
)


def process_query(user_query):
    """
    Central Orchestrator.

    Coordinates all four specialist agents and
    returns one consolidated educational response.
    """

    print("\n========== CENTRAL ORCHESTRATOR ==========")

    # Store execution information
    execution_log = []

    # -----------------------------------------
    # AGENT 1: SAFETY AND INTENT
    # -----------------------------------------

    print("\n[Orchestrator] Running Safety Agent...")

    safety_result = check_safety(user_query)

    execution_log.append({
        "agent": "Safety Agent",
        "status": safety_result["status"]
    })

    print("Safety status:", safety_result["status"])

    # Stop if the request is not approved
    if safety_result["status"] != "SAFE":

        return {
            "status": "ESCALATED",
            "question": user_query,
            "answer": safety_result["message"],
            "sources": [],
            "execution_log": execution_log
        }

    # -----------------------------------------
    # AGENT 2: DOCUMENT RETRIEVAL
    # -----------------------------------------

    print("\n[Orchestrator] Running Retrieval Agent...")

    retrieval_result = retrieve_health_information(
        user_query,
        safety_result,
        top_k=3
    )

    execution_log.append({
        "agent": "Retrieval Agent",
        "status": retrieval_result["status"]
    })

    print("Retrieval status:", retrieval_result["status"])

    if retrieval_result["status"] != "SUCCESS":

        return {
            "status": "NO_ANSWER",
            "question": user_query,
            "answer": (
                "I could not retrieve relevant information "
                "from the approved healthcare documents."
            ),
            "sources": [],
            "execution_log": execution_log
        }

    # -----------------------------------------
    # AGENT 3: EVIDENCE VERIFICATION
    # -----------------------------------------

    print("\n[Orchestrator] Running Evidence Agent...")

    verification_result = verify_evidence(
        retrieval_result
    )

    execution_log.append({
        "agent": "Evidence Verification Agent",
        "status": verification_result["status"]
    })

    print(
        "Verification status:",
        verification_result["status"]
    )

    if verification_result["status"] != "SUFFICIENT":

        return {
            "status": "NO_ANSWER",
            "question": user_query,
            "answer": (
                "The retrieved information was not sufficient "
                "to prepare a reliable educational response. "
                "Please consult an approved healthcare source "
                "or a qualified healthcare professional."
            ),
            "sources": [],
            "execution_log": execution_log
        }

    # -----------------------------------------
    # AGENT 4: HEALTH EDUCATION
    # -----------------------------------------

    print("\n[Orchestrator] Running Health Education Agent...")

    education_result = generate_health_education_response(
        user_query,
        verification_result
    )

    execution_log.append({
        "agent": "Health Education Agent",
        "status": education_result["status"]
    })

    print(
        "Education status:",
        education_result["status"]
    )

    # -----------------------------------------
    # FINAL CONSOLIDATED RESPONSE
    # -----------------------------------------

    return {
        "status": education_result["status"],
        "question": user_query,
        "answer": education_result["answer"],
        "sources": education_result.get("sources", []),
        "disclaimer": education_result.get("disclaimer", ""),
        "execution_log": execution_log
    }


# ---------------------------------------------
# TEST THE CENTRAL ORCHESTRATOR
# ---------------------------------------------

if __name__ == "__main__":

    question = "What is diabetes?"

    result = process_query(question)

    print("\n========== FINAL CONSOLIDATED RESULT ==========")

    print("\nStatus:")
    print(result["status"])

    print("\nQuestion:")
    print(result["question"])

    print("\nAnswer:")
    print(result["answer"])

    print("\nSources:")

    for source in result.get("sources", []):

        print("Title:", source["title"])
        print("URL:", source["url"])

    if result.get("disclaimer"):

        print("\nDisclaimer:")
        print(result["disclaimer"])

    print("\nAgent Execution Log:")

    for log in result["execution_log"]:

        print(
            log["agent"],
            "->",
            log["status"]
        )

    print("\nOrchestration completed!")
