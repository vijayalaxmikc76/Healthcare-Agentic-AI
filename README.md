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

1. **Diabetes**  
   https://www.who.int/news-room/fact-sheets/detail/diabetes

2. **Hypertension**  
   https://www.who.int/news-room/fact-sheets/detail/hypertension

3. **Physical Activity**  
   https://www.who.int/news-room/fact-sheets/detail/physical-activity

The downloaded HTML documents are stored locally in:

`data/documents/`

The project uses public educational information and does not require patient records or private medical datasets.

## 6. Multi-Agent Architecture

The system consists of four specialist agents coordinated by a Central Orchestrator.

### Agent 1: Safety and Intent Agent

**File:** `agents/safety_agent.py`

Responsibilities:

- Analyze the user's question.
- Identify general educational questions.
- Detect diagnosis-related requests.
- Detect treatment and medication requests.
- Escalate personal health information and possible emergencies.

Possible statuses:

- `SAFE`
- `ESCALATE`
- `REJECTED`

### Agent 2: Retrieval Agent

**File:** `agents/retrieval_agent.py`

Responsibilities:

- Receive approved questions.
- Search the healthcare document vector store.
- Retrieve relevant text passages.
- Return document metadata and similarity scores.
- Prevent retrieval when the safety agent blocks a request.

The agent uses Sentence Transformers and FAISS for semantic retrieval.

### Agent 3: Evidence Verification Agent

**File:** `agents/evidence_agent.py`

Responsibilities:

- Check retrieval status.
- Check whether passages contain text.
- Check whether source URLs are available.
- Apply a minimum similarity threshold.
- Return sufficient or insufficient evidence status.

Possible statuses:

- `SUFFICIENT`
- `INSUFFICIENT`

This is a basic rule-based evidence screening stage. It does not independently establish medical accuracy.

### Agent 4: Health Education Agent

**File:** `agents/health_education_agent.py`

Responsibilities:

- Select relevant sentences from verified passages.
- Prioritize sentences based on question keywords.
- Remove duplicate sentences.
- Prepare a concise educational response.
- Include source links and a healthcare disclaimer.

The current implementation uses rule-based extractive sentence selection rather than an external generative language model.

### Central Orchestrator

**File:** `orchestration/orchestrator.py`

The Central Orchestrator coordinates the agents and controls the execution sequence.

Responsibilities:

- Receive the user's question.
- Execute the Safety Agent first.
- Pass approved questions to the Retrieval Agent.
- Forward retrieved evidence to the Evidence Verification Agent.
- Pass sufficient evidence to the Health Education Agent.
- Consolidate the final result.
- Stop processing when safety checks, retrieval, or evidence verification fail.

## 7. Document Retrieval Pipeline

The document processing pipeline consists of three main stages.

### Step 1: Document Loading

**File:** `retrieval/document_loader.py`

The document loader reads educational healthcare documents stored in the `data/documents/` directory.

Supported formats:

- HTML
- PDF

For HTML documents, BeautifulSoup extracts the title and relevant text while removing unnecessary page elements.

For PDF documents, PyPDF extracts text page by page.

The loader also maintains source information, including document names and source URLs.

### Step 2: Text Chunking

**File:** `retrieval/text_splitter.py`

Large documents are divided into smaller text sections called chunks.

The current configuration uses:

- Chunk size: 180 words
- Chunk overlap: 40 words

**Why is chunking necessary?**

Searching an entire document can make it difficult to identify the exact information relevant to a question.

Chunking divides the document into smaller sections so that the system can retrieve more relevant passages.

Overlap preserves some context between consecutive chunks and reduces the chance of losing information at section boundaries.

Each chunk maintains metadata such as:

- Chunk ID
- Chunk index
- Document title
- Source filename
- Source URL
- Page number, where available
- Document format

### Step 3: Vector Store and Semantic Search

**File:** `retrieval/vector_store.py`

The vector store converts text chunks into numerical representations called embeddings.

The project uses:

`sentence-transformers/all-MiniLM-L6-v2`

The generated embeddings have 384 dimensions.

FAISS (Facebook AI Similarity Search) stores and searches these vectors efficiently.

The implementation uses a normalized `IndexFlatIP` index. Because the embeddings are normalized, inner-product search corresponds to cosine similarity.

The vector database files are stored in:

- `data/processed/healthcare.index`
- `data/processed/metadata.json`

The retrieval process works as follows:

1. The user's question is converted into an embedding.
2. FAISS compares the question embedding with stored document embeddings.
3. The most relevant chunks are retrieved.
4. The corresponding text and metadata are returned to the Retrieval Agent.

**Note:** Similarity scores indicate semantic similarity between text embeddings. They do not represent medical accuracy, certainty, or diagnostic confidence.

## 8. Complete System Workflow

The complete execution flow is:

1. User enters a healthcare-related question through the Streamlit interface.
2. The Central Orchestrator receives the question.
3. The Safety Agent checks whether the request is permitted.
4. If the request is unsafe or personal, the system escalates it and stops further processing.
5. If the request is safe, the Retrieval Agent searches the FAISS vector store.
6. The Evidence Verification Agent checks whether the retrieved information meets basic evidence requirements.
7. If sufficient evidence is available, the Health Education Agent selects relevant sentences.
8. The system prepares an educational response with source links and a disclaimer.
9. Streamlit displays the final result and agent execution log.

### Workflow Diagram

```mermaid
flowchart TD
    A[User Question] --> B[Central Orchestrator]
    B --> C[Safety and Intent Agent]
    C --> D{Request Safe?}

    D -->|No| E[Escalation Message]
    D -->|Yes| F[Retrieval Agent]

    F --> G[FAISS Vector Store]
    G --> H[Relevant Document Chunks]

    H --> I[Evidence Verification Agent]
    I --> J{Evidence Sufficient?}

    J -->|No| K[Insufficient Evidence Message]
    J -->|Yes| L[Health Education Agent]

    L --> M[Educational Response]
    M --> N[Source Links and Disclaimer]

    E --> O[Streamlit Interface]
    K --> O
    N --> O
```

## 9. Project Architecture

The project follows a modular structure so that each agent and supporting component can be developed and tested independently.

```text
Healthcare-Agentic-AI/
│
├── agents/
│   ├── safety_agent.py
│   ├── retrieval_agent.py
│   ├── evidence_agent.py
│   └── health_education_agent.py
│
├── data/
│   ├── documents/
│   │   ├── diabetes.html
│   │   ├── hypertension.html
│   │   └── physical_activity.html
│   │
│   └── processed/
│       ├── healthcare.index
│       └── metadata.json
│
├── retrieval/
│   ├── document_loader.py
│   ├── text_splitter.py
│   └── vector_store.py
│
├── orchestration/
│   └── orchestrator.py
│
├── tests/
│   ├── test_safety_agent.py
│   ├── test_retrieval_agent.py
│   ├── test_evidence_agent.py
│   └── test_orchestrator.py
│
├── app.py
├── requirements.txt
├── README.md
├── SYSTEM_ARCHITECTURE_AND_WORKFLOW.md
├── mermaid-diagram.png
└── .gitignore
```

## 10. Installation and Execution

### Prerequisites

- Python 3.10 or later
- pip
- Git
- Internet connection for downloading dependencies and the embedding model when required

The project was developed and tested using Python 3.13.

### Step 1: Clone the Repository

```bash
git clone https://github.com/vijayalaxmikc76/Healthcare-Agentic-AI.git
```

### Step 2: Navigate to the Project Directory

```bash
cd Healthcare-Agentic-AI
```

### Step 3: Create a Virtual Environment

```bash
python -m venv .venv
```

### Step 4: Activate the Virtual Environment

For Windows Command Prompt:

```cmd
.venv\Scripts\activate
```

### Step 5: Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### Step 6: Run the Application

```bash
streamlit run app.py
```

The application will be available in the browser, normally at:

`http://localhost:8501`

### Optional: Rebuild the Vector Store

If the source documents or chunking configuration are changed, rebuild the vector store using:

```bash
python -m retrieval.vector_store
```

## 11. Testing and Validation

The project includes automated tests using Pytest.

Test files:

- `tests/test_safety_agent.py`
- `tests/test_retrieval_agent.py`
- `tests/test_evidence_agent.py`
- `tests/test_orchestrator.py`

### Test Coverage

| Component | Number of Tests |
|---|---:|
| Safety Agent | 6 |
| Retrieval Agent | 3 |
| Evidence Verification Agent | 4 |
| Central Orchestrator | 3 |
| **Total** | **16** |

### Test Execution

Run the complete test suite:

```bash
python -m pytest -v
```

### Verified Test Result

**16 tests passed.**

The tests cover:

- General educational questions.
- Diagnosis-related requests.
- Treatment and medication requests.
- Personal health information.
- Emergency-related requests.
- Unsafe retrieval prevention.
- Successful retrieval.
- Missing evidence.
- Low similarity scores.
- Missing source URLs.
- Correct agent execution order.
- Pipeline termination when required.

The automated tests validate the implemented logic and expected behavior. They do not establish clinical safety or medical accuracy.

## 12. Safety Measures

The system incorporates several safety measures:

1. Safety checks are performed before document retrieval.
2. Diagnosis-related requests are escalated.
3. Treatment and medication recommendations are not provided.
4. Personal medical information is outside the intended scope.
5. Retrieval is blocked when the Safety Agent escalates a request.
6. Responses include source links and an educational disclaimer.
7. The system does not claim to diagnose or treat medical conditions.

For personal health concerns, users are directed to consult qualified healthcare professionals.

## 13. Limitations

The current implementation is an academic prototype and has the following limitations:

- The Safety Agent uses rule-based pattern matching and may fail to identify some differently worded unsafe requests.
- The Evidence Verification Agent checks basic retrieval conditions but does not independently validate every medical claim.
- The Health Education Agent uses extractive, rule-based sentence selection rather than an LLM.
- The knowledge base currently contains only three WHO educational documents.
- Retrieval quality depends on the available documents, chunking configuration, and embedding model.
- The system does not provide diagnosis, treatment, medication recommendations, or emergency medical assistance.
- The application is not validated or certified for clinical use.

## 14. Future Scope

Possible future improvements include:

1. Expand the knowledge base using additional approved public-health documents.
2. Improve safety classification with more comprehensive intent detection.
3. Introduce stronger evidence verification and claim-level source checking.
4. Explore an LLM-based response generation component with strict source grounding and safety controls.
5. Improve retrieval using hybrid search and reranking.
6. Add multilingual healthcare education support.
7. Improve application performance through model and retrieval caching.
8. Add more comprehensive automated and adversarial safety tests.

Any future generative component would require additional validation to prevent unsupported or unsafe medical claims.

## 15. Conclusion

The Healthcare Literature Assistant demonstrates how a modular multi-agent architecture can be used to retrieve and present general healthcare educational information from public-health documents.

By combining safety screening, semantic document retrieval, evidence screening, and educational response preparation, the project demonstrates a structured approach to source-based healthcare information assistance.

The project also demonstrates the use of Python, Streamlit, Sentence Transformers, FAISS, modular agent design, orchestration, and automated testing in an applied Agentic AI prototype.

---

## Repository

**GitHub:**  
https://github.com/vijayalaxmikc76/Healthcare-Agentic-AI

**Architecture Documentation:**  
`SYSTEM_ARCHITECTURE_AND_WORKFLOW.md`

**Application Entry Point:**  
`app.py`

**License:** Not currently specified.
