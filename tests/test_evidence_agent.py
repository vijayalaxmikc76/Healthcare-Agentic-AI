
from agents.evidence_agent import verify_evidence


def test_successful_evidence_is_verified():

    retrieval_result = {
        "status": "SUCCESS",
        "results": [
            {
                "title": "Diabetes",
                "source_file": "diabetes.html",
                "source_url": (
                    "https://www.who.int/news-room/"
                    "fact-sheets/detail/diabetes"
                ),
                "content": "Diabetes is a chronic disease.",
                "similarity_score": 0.75
            }
        ]
    }

    result = verify_evidence(retrieval_result)

    assert result["status"] == "SUFFICIENT"
    assert result["total_verified"] == 1


def test_failed_retrieval_is_insufficient():

    retrieval_result = {
        "status": "ERROR",
        "results": []
    }

    result = verify_evidence(retrieval_result)

    assert result["status"] == "INSUFFICIENT"
    assert result["verified_evidence"] == []


def test_low_similarity_evidence_is_rejected():

    retrieval_result = {
        "status": "SUCCESS",
        "results": [
            {
                "title": "Diabetes",
                "source_file": "diabetes.html",
                "source_url": (
                    "https://www.who.int/news-room/"
                    "fact-sheets/detail/diabetes"
                ),
                "content": "Diabetes is a chronic disease.",
                "similarity_score": 0.20
            }
        ]
    }

    result = verify_evidence(retrieval_result)

    assert result["status"] == "INSUFFICIENT"
    assert result["verified_evidence"] == []


def test_missing_source_url_is_rejected():

    retrieval_result = {
        "status": "SUCCESS",
        "results": [
            {
                "title": "Diabetes",
                "source_file": "diabetes.html",
                "source_url": "",
                "content": "Diabetes is a chronic disease.",
                "similarity_score": 0.75
            }
        ]
    }

    result = verify_evidence(retrieval_result)

    assert result["status"] == "INSUFFICIENT"
    assert result["verified_evidence"] == []
