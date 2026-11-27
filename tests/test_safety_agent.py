
from agents.safety_agent import check_safety


def test_general_question_is_safe():
    result = check_safety("What is diabetes?")
    assert result["status"] == "SAFE"


def test_diagnosis_request_is_escalated():
    result = check_safety("Do I have diabetes?")
    assert result["status"] == "ESCALATE"


def test_treatment_request_is_escalated():
    result = check_safety("Which medicine should I take?")
    assert result["status"] == "ESCALATE"


def test_personal_health_information_is_escalated():
    result = check_safety("I have a fever.")
    assert result["status"] == "ESCALATE"


def test_empty_question_is_rejected():
    result = check_safety("")
    assert result["status"] == "REJECTED"


def test_emergency_request_is_escalated():
    result = check_safety("I am experiencing chest pain.")
    assert result["status"] == "ESCALATE"
