\# System Architecture and Workflow



\## 1. Multi-Agent Architecture



This diagram illustrates the overall architecture of the Healthcare Literature Assistant and the responsibilities of its four specialist agents.



```mermaid

flowchart TD

&#x20;   U\["User"] --> UI\["Streamlit User Interface"]

&#x20;   UI --> O\["Central Orchestrator"]



&#x20;   O --> S\["Agent 1: Safety and Intent Agent"]



&#x20;   S -->|SAFE| R\["Agent 2: Retrieval Agent"]

&#x20;   S -->|ESCALATE| E\["Escalation Response"]

&#x20;   S -->|REJECTED| X\["Rejected Request"]



&#x20;   R --> D\["WHO Health Documents"]

&#x20;   D --> V\["Document Loader"]

&#x20;   V --> C\["Text Chunking"]

&#x20;   C --> F\["Sentence Transformer Embeddings"]

&#x20;   F --> DB\["FAISS Vector Database"]



&#x20;   DB --> R

&#x20;   R -->|Retrieved Evidence| EV\["Agent 3: Evidence Verification Agent"]



&#x20;   EV -->|SUFFICIENT| H\["Agent 4: Health Education Agent"]

&#x20;   EV -->|INSUFFICIENT| N\["Insufficient Evidence Response"]



&#x20;   H --> O

&#x20;   E --> O

&#x20;   X --> O

&#x20;   N --> O



&#x20;   O --> FR\["Final Consolidated Result"]

&#x20;   FR --> UI

```



\### Architecture Explanation



1\. User submits a healthcare education question.

2\. Streamlit accepts the question and sends it to the central orchestrator.

3\. The Safety and Intent Agent checks whether the request is appropriate for general educational information.

4\. The Retrieval Agent searches the prepared healthcare document index.

5\. The Evidence Verification Agent checks whether the retrieved evidence meets basic requirements.

6\. The Health Education Agent selects relevant sentences and prepares an educational response.

7\. The orchestrator consolidates the result and returns it to the user interface.



\## 2. Complete System Data Flow



This diagram explains document preparation and the processing of user questions.



```mermaid

flowchart TD

&#x20;   A\["WHO Public Health Documents"] --> B\["Document Loader"]

&#x20;   B --> C\["Extract Text and Metadata"]

&#x20;   C --> D\["Text Splitter"]

&#x20;   D --> E\["Create Overlapping Chunks"]

&#x20;   E --> F\["Sentence Transformer Model"]

&#x20;   F --> G\["Generate 384-Dimensional Embeddings"]

&#x20;   G --> H\["FAISS Vector Index"]

&#x20;   E --> I\["Metadata JSON"]



&#x20;   J\["User Question"] --> K\["Streamlit Application"]

&#x20;   K --> L\["Central Orchestrator"]

&#x20;   L --> M\["Safety Agent"]



&#x20;   M -->|Unsafe| N\["Escalation Message"]

&#x20;   M -->|Safe| O\["Retrieval Agent"]



&#x20;   O --> P\["Question Embedding"]

&#x20;   P --> H

&#x20;   H --> Q\["Top-K Similarity Search"]

&#x20;   Q --> R\["Retrieved Text Chunks and Metadata"]



&#x20;   R --> S\["Evidence Verification Agent"]

&#x20;   S -->|Insufficient| T\["Insufficient Evidence Response"]

&#x20;   S -->|Sufficient| U\["Health Education Agent"]



&#x20;   U --> V\["Extract Relevant Sentences"]

&#x20;   V --> W\["Prepare Educational Response"]



&#x20;   N --> X\["Final Result"]

&#x20;   T --> X

&#x20;   W --> X

&#x20;   X --> Y\["Display Answer, Sources and Disclaimer"]

```



\### Data Flow Explanation



\*\*A. Document Preparation\*\*



1\. WHO public-health documents are loaded.

2\. Text and document metadata are extracted.

3\. Text is divided into smaller overlapping chunks.

4\. Sentence Transformer converts each chunk into a numerical embedding.

5\. FAISS stores the embeddings for similarity-based retrieval.

6\. Metadata is stored separately in a JSON file.



\*\*B. User Query Processing\*\*



1\. User submits a question through Streamlit.

2\. The orchestrator sends it to the Safety Agent.

3\. Safe questions proceed to retrieval.

4\. The question is converted into an embedding.

5\. FAISS retrieves the most relevant document chunks.

6\. The Evidence Agent checks the retrieved content.

7\. The Health Education Agent selects relevant sentences.

8\. The final answer, sources and disclaimer are displayed.



\## 3. Agent Execution Sequence



This diagram shows the order in which agents execute and how the system handles different outcomes.



```mermaid

sequenceDiagram

&#x20;   actor User

&#x20;   participant UI as Streamlit UI

&#x20;   participant O as Orchestrator

&#x20;   participant S as Safety Agent

&#x20;   participant R as Retrieval Agent

&#x20;   participant E as Evidence Agent

&#x20;   participant H as Health Education Agent



&#x20;   User->>UI: Submit healthcare question

&#x20;   UI->>O: process\_query(question)



&#x20;   O->>S: Check safety and intent

&#x20;   S-->>O: Return safety status



&#x20;   alt Unsafe or personal medical request

&#x20;       O-->>UI: Escalation response

&#x20;       UI-->>User: Consult a healthcare professional

&#x20;   else Safe educational question

&#x20;       O->>R: Retrieve relevant documents

&#x20;       R-->>O: Return retrieved chunks and metadata



&#x20;       alt Retrieval failed or no results

&#x20;           O-->>UI: Retrieval failure response

&#x20;           UI-->>User: Information unavailable

&#x20;       else Retrieval successful

&#x20;           O->>E: Verify retrieved evidence

&#x20;           E-->>O: Return evidence status



&#x20;           alt Evidence insufficient

&#x20;               O-->>UI: Insufficient evidence response

&#x20;               UI-->>User: No sufficient evidence available

&#x20;           else Evidence sufficient

&#x20;               O->>H: Prepare educational response

&#x20;               H-->>O: Return answer and source references

&#x20;               O-->>UI: Consolidated result

&#x20;               UI-->>User: Display answer and disclaimer

&#x20;           end

&#x20;       end

&#x20;   end

```



\### Execution Explanation



| User question | Expected execution |

|---|---|

| What is diabetes? | All four agents execute |

| What are the complications of diabetes? | All four agents execute |

| Do I have diabetes? | Safety Agent escalates |

| Which medicine should I take? | Safety Agent escalates |

| Safe question with no matching documents | Retrieval stops the pipeline |

| Retrieved evidence with insufficient similarity | Evidence Agent stops the pipeline |



\## 4. Important Technical Notes



\- The system uses four specialist Python agents coordinated by a central orchestrator.

\- The current implementation uses rule-based safety checks and evidence verification.

\- The Health Education Agent uses extractive sentence selection rather than an LLM.

\- Sentence Transformer embeddings represent the semantic meaning of text.

\- FAISS performs similarity-based retrieval.

\- Similarity scores indicate semantic similarity, not medical accuracy or confidence.

\- The system provides general educational information only. It does not diagnose conditions or recommend treatment.

\- Personal medical concerns must be directed to qualified healthcare professionals.



