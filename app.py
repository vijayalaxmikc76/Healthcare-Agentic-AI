
import streamlit as st

from orchestration.orchestrator import process_query


# --------------------------------------------------
# PAGE CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="Healthcare Literature Assistant",
    page_icon="🏥",
    layout="centered"
)


# --------------------------------------------------
# PAGE HEADER
# --------------------------------------------------

st.title("🏥 Healthcare Literature Assistant")

st.write(
    "An Agentic AI system that provides general "
    "healthcare education using approved public-health documents."
)

st.info(
    "This assistant is for educational purposes only. "
    "Do not enter personal medical information, symptoms, "
    "test results, or prescription details."
)

st.divider()


# --------------------------------------------------
# QUESTION INPUT
# --------------------------------------------------

st.subheader("Ask a Healthcare Question")

with st.form("healthcare_question_form"):

    user_question = st.text_area(
        "Enter your question:",
        placeholder="Example: What is diabetes?",
        height=100
    )

    submitted = st.form_submit_button(
        "Submit Question",
        type="primary",
        use_container_width=True
    )


# --------------------------------------------------
# PROCESS USER QUESTION
# --------------------------------------------------

if submitted:

    if not user_question.strip():

        st.warning("Please enter a question first.")

    else:

        with st.spinner(
            "Processing your question through the AI agents..."
        ):

            try:

                result = process_query(user_question.strip())

                st.session_state["healthcare_result"] = result

            except Exception as error:

                st.error(
                    "An unexpected error occurred while "
                    "processing your question."
                )

                st.exception(error)


# --------------------------------------------------
# DISPLAY CONSOLIDATED RESULT
# --------------------------------------------------

if "healthcare_result" in st.session_state:

    result = st.session_state["healthcare_result"]

    st.divider()

    st.subheader("Assistant Response")

    # Status
    status = result.get("status", "UNKNOWN")

    if status == "SUCCESS":

        st.success("Status: SUCCESS")

    elif status == "ESCALATED":

        st.warning("Status: ESCALATED")

    else:

        st.warning(f"Status: {status}")

    # Question
    st.markdown("**Your Question:**")

    st.write(result.get("question", ""))

    # Answer
    st.markdown("**Answer:**")

    st.write(result.get("answer", ""))

    # Sources
    sources = result.get("sources", [])

    if sources:

        st.markdown("### Sources")

        for source in sources:

            title = source.get("title", "Healthcare source")
            url = source.get("url", "")

            if url:

                st.markdown(
                    f"- [{title}]({url})"
                )

    # Disclaimer
    disclaimer = result.get("disclaimer", "")

    if disclaimer:

        st.divider()

        st.caption("Healthcare Disclaimer")

        st.write(disclaimer)

    # Agent execution log
    execution_log = result.get("execution_log", [])

    if execution_log:

        st.divider()

        st.subheader("Agent Execution Log")

        for agent in execution_log:

            agent_name = agent.get("agent", "Unknown Agent")
            agent_status = agent.get("status", "UNKNOWN")

            st.write(
                f"**{agent_name}** — {agent_status}"
            )


# --------------------------------------------------
# FOOTER
# --------------------------------------------------

st.divider()

st.caption(
    "Healthcare Literature Assistant | "
    "Educational AI Project"
)
