# Healthcare Literature Assistant
### An Agentic AI System for Healthcare Education

## 1. Project Overview

The Healthcare Literature Assistant is an educational multi-agent AI system that answers general healthcare-related questions using approved public-health documents.

The system uses multiple specialized agents to check user intent, retrieve relevant information, verify basic evidence requirements, and generate an educational response.

It is designed to provide source-based healthcare information while preventing the system from handling personal diagnosis, treatment recommendations, or personal medical information.

**Important:** This project is an educational prototype, not a medical diagnostic system or a substitute for professional healthcare advice.

## 2. Problem Statement

Healthcare information is widely available online, but users may find it difficult to identify reliable sources and understand relevant information.

A system is needed that can:

- Retrieve information from approved public-health documents.
- Provide relevant educational explanations.
- Display the original information sources.
- Identify requests outside the system's permitted scope.
- Prevent unsafe requests from proceeding through the information retrieval pipeline.

## 3. Project Objectives

1. Develop a multi-agent architecture for healthcare information retrieval.
2. Use semantic search to identify relevant document passages.
3. Introduce safety and intent classification before retrieval.
4. Verify basic evidence requirements before generating responses.
5. Provide source-linked educational answers.
6. Build a user-friendly interface using Streamlit.
7. Test individual agents and the complete orchestration workflow.

## 4. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| Streamlit | Web application interface |
| Sentence Transformers | Text embedding generation |
| all-MiniLM-L6-v2 | Embedding model |
| FAISS | Vector similarity search |
| BeautifulSoup4 | HTML document text extraction |
| PyPDF | PDF text extraction |
| NumPy | Numerical operations |
| Pytest | Automated testing |

## 5. Dataset and Knowledge Sources

The prototype uses publicly available educational fact sheets from the World Health Organization (WHO).

Documents included:

1. Diabetes
   https://www.who.int/news-room/fact-sheets/detail/diabetes

2. Hypertension
   https://www.who.int/news-room/fact-sheets/detail/hypertension

3. Physical Activity
   https://www.who.int/news-room/fact-sheets/detail/physical-activity

The downloaded HTML documents are stored locally in:

`data/documents/`

The project uses public educational information and does not require patient records or private medical datasets.

## 6. Multi-Agent Architecture

The system consists of four specialist agents coordinated by a Central Orchestrator.

### Agent 1: Safety and Intent Agent

File: `agents/safety_agent.py`

Responsibilities:

- Analyze the user's question.
- Identify general educational questions.
- Detect diagnosis-related requests.
- Detect treatment and medication requests.
- Escalate personal health information and possible emergencies.

Possible statuses:

- SAFE
- ESCALATE
- REJECTED

### Agent 2: Retrieval Agent

File: `agents/retrieval_agent.py`

Responsibilities:

- Receive approved questions.
- Search the healthcare document vector store.
- Retrieve relevant text passages.
- Return document metadata and similarity scores.

The agent uses Sentence Transformers and FAISS for semantic retrieval.

### Agent 3: Evidence Verification Agent

File: `agents/evidence_agent.py`

Responsibilities:

- Check retrieval status.
- Check whether passages contain text.
- Check whether source URLs are available.
- Apply a minimum similarity threshold.
- Return sufficient or insufficient evidence status.

This is a basic rule-based evidence screening stage. It does not independently establish medical accuracy.

### Agent 4: Health Education Agent

File: `agents/health_education_agent.py`

Responsibilities:

- Select relevant sentences from verified passages.
- Prioritize sentences based on question keywords.
- Remove duplicate sentences.
- Prepare a concise educational response.
- Include source links and a healthcare disclaimer.

The current implementation uses rule-based extractive sentence selection rather than an external generative language model.

## 7. Document Retrieval Pipeline

The document processing pipeline consists of three main stages.

### Step 1: Document Loading

File: `retrieval