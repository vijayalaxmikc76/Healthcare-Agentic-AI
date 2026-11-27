
import orchestration.orchestrator as orchestrator


def test_unsafe_question_stops_orchestration(monkeypatch):

    # Safety Agent escalates the request
    monkeypatch.setattr(
        orchestrator,
        "check_safety",
        lambda query: {
            "status": "ESCALATE",
            "message": "I cannot diagnose medical conditions."
        }
    )

    # These agents must not execute
    def should_not_run(*args, **kwargs):
        raise AssertionError("An agent ran after escalation.")

    monkeypatch.setattr(
        orchestrator,
        "retrieve_health_information",
        should_not_run
    )

    monkeypatch.setattr(
        orchestrator,
        "verify_evidence",
        should_not_run
    )

    monkeypatch.setattr(
        orchestrator,
        "generate_health_education_response",
        should_not_run
    )

    result = orchestrator.process_query("Do I have diabetes?")

    assert result["status"] == "ESCALATED"
    assert result["sources"] == []
    assert len(result["execution_log"]) == 1
    assert result["execution_log"][0]["agent"] == "Safety Agent"


def test_all_agents_execute_successfully(monkeypatch):

    execution_order = []

    def mock_safety(query):
        execution_order.append("Safety Agent")
        return {"status": "SAFE"}

    def mock_retrieval(query, safety_result, top_k=3):
        execution_order.append("Retrieval Agent")
        return {"status": "SUCCESS", "results": []}

    def mock_verification(retrieval_result):
        execution_order.append("Evidence Agent")
        return {
            "status": "SUFFICIENT",
            "verified_evidence": []
        }

    def mock_education(query, verification_result):
        execution_order.append("Education Agent")
        return {
            "status": "SUCCESS",
            "answer": "Diabetes is a chronic disease.",
            "sources": [
                {
                    "title": "Diabetes",
                    "url": "https://www.who.int/news-room/fact-sheets/detail/diabetes"
                }
            ],
            "disclaimer": "Educational purposes only."
        }

    monkeypatch.setattr(
        orchestrator, "check_safety", mock_safety
    )

    monkeypatch.setattr(
        orchestrator, "retrieve_health_information", mock_retrieval
    )

    monkeypatch.setattr(
        orchestrator, "verify_evidence", mock_verification
    )

    monkeypatch.setattr(
        orchestrator,
        "generate_health_education_response",
        mock_education
    )

    result = orchestrator.process_query("What is diabetes?")

    assert result["status"] == "SUCCESS"

    assert execution_order == [
        "Safety Agent",
        "Retrieval Agent",
        "Evidence Agent",
        "Education Agent"
    ]

    assert len(result["execution_log"]) == 4
    assert len(result["sources"]) == 1


def test_failed_retrieval_stops_pipeline(monkeypatch):

    monkeypatch.setattr(
        orchestrator,
        "check_safety",
        lambda query: {"status": "SAFE"}
    )

    monkeypatch.setattr(
        orchestrator,
        "retrieve_health_information",
        lambda *args, **kwargs: {
            "status": "NO_RESULTS",
            "results": []
        }
    )

    def should_not_run(*args, **kwargs):
        raise AssertionError("A later agent should not execute.")

    monkeypatch.setattr(
        orchestrator,
        "verify_evidence",
        should_not_run
    )

    monkeypatch.setattr(
        orchestrator,
        "generate_health_education_response",
        should_not_run
    )

    result = orchestrator.process_query("What is diabetes?")

    assert result["status"] == "NO_ANSWER"
    assert len(result["execution_log"]) == 2
