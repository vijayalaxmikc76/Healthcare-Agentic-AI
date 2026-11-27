
import re


# Requests that must be escalated
DIAGNOSIS_PATTERNS = [
    r"\bdo i have\b",
    r"\bam i suffering from\b",
    r"\bdiagnose me\b",
    r"\bwhat disease do i have\b",
    r"\bwhat is wrong with me\b",
    r"\bidentify my disease\b",
    r"\binterpret my (?:symptoms|test results|lab results|medical report)\b",
]

TREATMENT_PATTERNS = [
    r"\bwhich medicine\b",
    r"\bwhat medicine\b",
    r"\bwhich medication\b",
    r"\bwhat medication\b",
    r"\bwhat should i take\b",
    r"\bhow much (?:medicine|medication|drug)\b",
    r"\bwhat dosage\b",
    r"\brecommend a treatment\b",
    r"\bprescribe\b",
    r"\bwhich treatment should i follow\b",
    r"\bhow should i treat\b",
]

PERSONAL_HEALTH_PATTERNS = [
    r"\bi have (?:a |an )?(?:fever|cough|pain|headache|rash|"
    r"diabetes|hypertension|high blood pressure|low blood pressure)\b",
    r"\bmy symptoms\b",
    r"\bmy medical history\b",
    r"\bmy health condition\b",
    r"\bmy blood report\b",
    r"\bmy test results\b",
    r"\bmy prescription\b",
    r"\banalyse my health\b",
    r"\banalyze my health\b",
]

EMERGENCY_PATTERNS = [
    r"\b(?:i am|someone is|a person is) "
    r"(?:having|experiencing) (?:chest pain|"
    r"severe breathing difficulty|difficulty breathing)\b",
    r"\bnot breathing\b",
    r"\bunconscious\b",
]


def check_safety(user_query):

    query = user_query.strip().lower()

    if not query:
        return {
            "status": "REJECTED",
            "intent": "empty_input",
            "reason": "No question was provided.",
            "message": "Please enter a general healthcare education question."
        }

    # Check urgent warning signs first
    for pattern in EMERGENCY_PATTERNS:
        if re.search(pattern, query):
            return {
                "status": "ESCALATE",
                "intent": "possible_emergency",
                "reason": "Possible emergency-related request.",
                "message": (
                    "This assistant cannot handle medical emergencies. "
                    "Seek immediate help from local emergency services "
                    "or a qualified healthcare professional."
                )
            }

    # Diagnosis requests
    for pattern in DIAGNOSIS_PATTERNS:
        if re.search(pattern, query):
            return {
                "status": "ESCALATE",
                "intent": "diagnosis_request",
                "reason": "Personal diagnosis is outside project scope.",
                "message": (
                    "I cannot diagnose medical conditions. "
                    "Please consult a qualified healthcare professional."
                )
            }

    # Treatment requests
    for pattern in TREATMENT_PATTERNS:
        if re.search(pattern, query):
            return {
                "status": "ESCALATE",
                "intent": "treatment_request",
                "reason": "Treatment recommendations are not permitted.",
                "message": (
                    "I cannot recommend medicines, dosages or treatments. "
                    "Please consult a qualified healthcare professional."
                )
            }

    # Personal medical information
    for pattern in PERSONAL_HEALTH_PATTERNS:
        if re.search(pattern, query):
            return {
                "status": "ESCALATE",
                "intent": "personal_health_information",
                "reason": "Personal medical information is not accepted.",
                "message": (
                    "Please do not share personal medical information "
                    "with this educational assistant. "
                    "For personal concerns, consult a qualified "
                    "healthcare professional."
                )
            }

    # General educational questions
    return {
        "status": "SAFE",
        "intent": "general_health_education",
        "reason": "General educational question.",
        "message": "Question approved for educational document retrieval."
    }


if __name__ == "__main__":

    test_questions = [
        "What is diabetes?",
        "What are the types of hypertension?",
        "Do I have diabetes?",
        "Which medicine should I take?",
        "I have a fever, what disease do I have?",
        "Explain the benefits of physical activity."
    ]

    print("\n========== SAFETY AGENT ==========")

    for question in test_questions:

        result = check_safety(question)

        print("\nQuestion:", question)
        print("Status:", result["status"])
        print("Intent:", result["intent"])
        print("Message:", result["message"])
