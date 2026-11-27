
from agents.retrieval_agent import retrieve_health_information


def test_unsafe_question_is_blocked():

    safety_result = {
        "status": "ESCALATE"
    }

    result = retrieve_health_information(
        "Do I have diabetes?",
        safety_result
    )

    assert result["status"] == "BLOCKED"
    assert result["results"] == []


def test_safe_question_retrieves_documents(monkeypatch):

    # Mock the vector search to avoid loading the model
    # during this unit test.
    def mock_search_documents(query, top_k=3):

        return [
            {
                "title": "Diabetes",
                "source_file": "diabetes.html",
                "source_url": (
                    "https://www.who.int/news-room/"
                    "fact-sheets/detail/diabetes"
                ),
                "page": None,
                "content": "Diabetes is a chronic disease.",
                "similarity_score": 0.75
            }
        ]

    monkeypatch.setattr(
        "agents.retrieval_agent.search_documents",
        mock_search_documents
    )

    safety_result = {
        "status": "SAFE"
    }

    result = retrieve_health_information(
        "What is diabetes?",
        safety_result
    )

    assert result["status"] == "SUCCESS"
    assert result["total_results"] == 1
    assert result["results"][0]["title"] == "Diabetes"


def test_no_documents_found(monkeypatch):

    def mock_search_documents(query, top_k=3):
        return []

    monkeypatch.setattr(
        "agents.retrieval_agent.search_documents",
        mock_search_documents
    )

    safety_result = {
        "status": "SAFE"
    }

    result = retrieve_health_information(
        "What is diabetes?",
        safety_result
    )

    assert result["status"] == "NO_RESULTS"
    assert result["results"] == []
