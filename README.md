# BAKULI AI STUDY STUDIO

### Powered by Mariposa, an Agentic AI Learning Companion

**Understand. Practise. Evaluate. Adapt.**

[![Python](https://img.shields.io/badge/Python-Backend-3776AB)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Backend-009688)](https://fastapi.tiangolo.com/)
[![LangGraph](https://img.shields.io/badge/LangGraph-Agent_Orchestration-7951AC)](https://www.langchain.com/langgraph)
[![MCP](https://img.shields.io/badge/MCP-Tool_Integration-333333)](https://modelcontextprotocol.io/)
[![Status](https://img.shields.io/badge/Status-Working_Prototype-green)](https://bakuli.onrender.com/)

**AI Agent Championship | January 2027**

[Explore the Live Prototype](https://bakuli.onrender.com/)

## Table of Contents

- [Overview](#overview)
- [The Problem](#the-problem)
- [Our Solution](#our-solution)
- [Meet Mariposa](#meet-mariposa)
- [Implemented Features](#implemented-features)
- [System Architecture](#system-architecture)
- [Agentic Learning Workflow](#agentic-learning-workflow)
- [What Makes Mariposa Agentic?](#what-makes-mariposa-agentic)
- [Model Context Protocol Integration](#model-context-protocol-integration)
- [Technology Stack](#technology-stack)
- [Getting Started](#getting-started)
- [Project Structure](#project-structure)
- [Responsible AI and Governance](#responsible-ai-and-governance)
- [Evaluation](#evaluation)
- [Current Limitations](#current-limitations)
- [Development Roadmap](#development-roadmap)
- [Long-Term Vision](#long-term-vision)
- [Developer](#developer)

## Overview

**Championship configuration** — LangGraph coordinates local stdio MCP tools.
Mariposa selects cited source excerpts, builds rule-based quizzes and recommends
the next activity. Recall is ungraded self-review. OpenAI, Ollama, remote MCP
and paid search are off. No model downloads or startup are needed. Live semantic
evaluation is deferred until after submission. Web page import is disabled.
Learners can search arXiv, open external links and save summaries. Search sends
the topic to arXiv and may fall back to curated resources.

The hosted results linked to the December prototype do not verify this build.
The default pilot has no account isolation. Use non-sensitive material only.

BAKULI AI STUDY STUDIO is an agentic AI-powered learning platform designed to help learners understand, practise and retain knowledge through personalised, interactive and adaptive learning experiences.

At the heart of BAKULI is **Mariposa**, an AI learning agent that transforms study materials into structured explanations, interactive assessments, active recall exercises and personalised learning recommendations.

Rather than simply providing answers, Mariposa guides learners through a structured learning process that encourages comprehension, independent thinking and knowledge retention.

BAKULI is currently a working prototype developed for the AI Agent Championship, with a long-term vision of becoming an accessible, scalable and responsible AI learning platform.

## The Problem

Access to information does not necessarily translate into effective learning.

Learners frequently struggle with:

- Understanding complex academic concepts independently.
- Navigating large volumes of educational material.
- Identifying gaps in their understanding.
- Finding relevant and credible learning resources.
- Retaining knowledge beyond examinations.
- Accessing personalised educational support.
- Managing fragmented learning resources and study notes.

These challenges are particularly significant in underserved communities, where access to educational resources, individualised tutoring and reliable internet connectivity may be limited.

While conventional AI assistants can provide immediate answers, effective learning requires more than information retrieval. It requires practice, feedback, reflection and adaptation.

## Our Solution

BAKULI brings these learning activities together within a dedicated AI-powered study workspace.

Learners can:

1. Provide their own study materials.
2. Ask questions about concepts they want to understand.
3. Receive source-grounded explanations.
4. Complete interactive comprehension assessments.
5. Receive feedback based on their responses.
6. Discover relevant academic resources.
7. Create and manage study notes.
8. Practise active recall.
9. Receive recommendations for subsequent learning activities.

The objective is not simply to help learners find answers, but to help them develop a deeper understanding of what they are learning.

## Meet Mariposa

**Mariposa is the agentic AI learning engine powering BAKULI AI STUDY STUDIO.**

The name Mariposa, meaning butterfly in Spanish, represents transformation, growth and the continuous evolution of knowledge.

Mariposa is a stateful AI agent orchestrated using LangGraph and equipped with tools through the Model Context Protocol (MCP).

The agent coordinates a structured learning workflow that retrieves relevant information, explains concepts, generates assessments, evaluates learner responses and recommends appropriate next steps.

**Understand → Practise → Evaluate → Adapt**

Mariposa operates within a controlled educational workflow, maintaining learner participation and oversight throughout the learning process.

## Implemented Features

### 1. Intelligent Document Learning

Learners can provide study materials through PDF documents, text files, images containing text and saved search summaries. Mariposa explains by selecting relevant sentences verbatim with source references. Image text extraction requires the appropriate OCR dependencies.

### 2. Adaptive Assessments

Mariposa creates rule-based comprehension questions, checks quiz selections and adapts subsequent learning activities based on performance. The assessment workflow helps learners identify gaps in their understanding and receive targeted feedback.

### 3. Active Recall

BAKULI incorporates active recall exercises that encourage learners to retrieve information from memory rather than relying exclusively on passive reading.

### 4. Academic Resource Discovery

Integration with the arXiv API enables learners to discover relevant scientific and academic research papers beyond their uploaded study materials. The discovery tool can use Brave when configured in its own process. The standard local MCP subprocess defaults to arXiv.

### 5. Study Workspace

BAKULI provides a dedicated workspace for managing study materials, learning activities, personal study notes, learning goals, study progress and active recall exercises.

### 6. Study Memory

Browser-based storage preserves selected study materials, notes, workspace drafts and learning records on the learner's device. Short-lived server-side sessions maintain the state of active learning workflows. Persistent cross-device conversational memory is not yet available.

### 7. Agent Transparency

Learning workflows expose structured execution traces, tool interactions and selected agent decisions, supporting debugging, evaluation and responsible agent development.

## System Architecture

BAKULI uses a modular architecture that separates the learner interface, backend services, agent orchestration, tool integration and storage.

```mermaid
flowchart TD
    U["Learner"] <--> UI["BAKULI AI Study Workspace"]
    UI <--> API["FastAPI Backend"]

    subgraph AGENT["Agentic AI Intelligence Layer"]
        M["MARIPOSA"]
        LG["LangGraph Orchestration"]
        M <--> LG
        LG --> R["Knowledge Retrieval"]
        LG --> E["Concept Explanation"]
        LG --> Q["Adaptive Assessment"]
        LG --> A["Learning Adaptation"]
    end

    API <--> M

    subgraph TOOLS["Tool Integration Layer"]
        MC["MCP Client"]
        MS["MCP Learning Tools Server"]
        RT["Retrieve Passages"]
        AT["Generate Assessment"]
        NT["Recommend Activity"]
        MC <--> MS
        MS --> RT
        MS --> AT
        MS --> NT
    end

    LG <--> MC

    subgraph MODEL["Model Layer"]
        LLM["Optional OpenAI model - off"]
        FB["Deterministic Fallback"]
    end

    LG <--> LLM
    LG --> FB

    subgraph SERVICES["Supporting Application Services"]
        DOC["Document Processing"]
        ARX["arXiv Research Discovery"]
        REC["Active Recall"]
        OBS["Observability and Agent Traces"]
    end

    API --> DOC
    API --> ARX
    API --> REC
    LG --> OBS

    subgraph MEMORY["Storage and Memory Layer"]
        DB["SQLite Session Storage"]
        IDB["IndexedDB"]
        LS["LocalStorage"]
    end

    API <--> DB
    UI <--> IDB
    UI <--> LS

    classDef agent fill:#7951ac,color:#ffffff,stroke:#583780
    classDef service fill:#e8f1fb,color:#23476c,stroke:#7299c1
    classDef learner fill:#e9f5ed,color:#235c3c,stroke:#6da982
    classDef memory fill:#fff4e5,color:#854d0e,stroke:#d4a35c
    class M,LG agent
    class MC,MS,RT,AT,NT,LLM,FB,DOC,ARX,REC,OBS service
    class U,UI learner
    class DB,IDB,LS memory
```

| Layer | Responsibility |
|---|---|
| Presentation | Interactive learning workspace |
| Application | API requests, materials and learning sessions |
| Agent intelligence | Stateful learning activities through LangGraph |
| Tool integration | Learning tools through MCP |
| Model | Optional only. The pilot uses excerpts and rule-based assessment |
| Supporting services | Document processing, academic discovery, recall and observability |
| Storage | Workflow sessions and browser-based study memory |

## Agentic Learning Workflow

Mariposa uses LangGraph to coordinate learning activities through explicit workflow state and structured execution stages.

```mermaid
flowchart TD
    START(["Start Learning Session"]) --> INPUT["Learner Question and Study Material"]
    INPUT --> RETRIEVE["Retrieve Relevant Passages"]
    RETRIEVE --> EXPLAIN["Generate Grounded Explanation"]
    EXPLAIN --> PLAN["Plan Learning Activity"]
    PLAN --> QUIZ["Generate Assessment"]
    QUIZ --> HUMAN["Human-in-the-Loop: Learner Submits Answer"]
    HUMAN --> EVAL["Evaluate Learner Response"]
    EVAL --> DECISION{"Understanding Demonstrated?"}
    DECISION -->|Yes| POS["Positive Feedback"]
    DECISION -->|No| NEG["Corrective Feedback"]
    POS --> ADAPT["Adapt Learning Activity"]
    NEG --> ADAPT
    ADAPT --> REC["Recommend Next Learning Activity"]
    REC --> PROGRESS["Record Learning Progress"]
    PROGRESS --> NEXT{"Continue Learning?"}
    NEXT -->|Yes| INPUT
    NEXT -->|No| END(["End Learning Session"])
    RETRIEVE -.-> TRACE["Agent Execution Trace"]
    EXPLAIN -.-> TRACE
    QUIZ -.-> TRACE
    EVAL -.-> TRACE
    ADAPT -.-> TRACE
    classDef agent fill:#7951ac,color:#ffffff,stroke:#583780
    classDef human fill:#e8f1fb,color:#23476c,stroke:#7299c1
    classDef positive fill:#e9f5ed,color:#235c3c,stroke:#6da982
    classDef corrective fill:#fff4e5,color:#854d0e,stroke:#d4a35c
    classDef trace fill:#f3f4f6,color:#374151,stroke:#9ca3af
    class RETRIEVE,EXPLAIN,PLAN,QUIZ,EVAL,ADAPT,REC agent
    class INPUT,HUMAN human
    class POS,PROGRESS positive
    class NEG corrective
    class TRACE trace
```

| Stage | Agent Responsibility |
|---|---|
| Retrieve | Identify relevant passages from study material |
| Explain | Generate a grounded explanation |
| Plan | Determine an appropriate learning activity |
| Assess | Generate comprehension questions |
| Review | Process the learner's submitted response |
| Evaluate | Determine demonstrated understanding |
| Adapt | Adjust activities based on performance |
| Recommend | Suggest an appropriate next step |

The diagrams represent the conceptual system architecture and learning lifecycle rather than an exact export of every LangGraph node and conditional edge.

## What Makes Mariposa Agentic?

| Capability | Implementation |
|---|---|
| Goal-oriented behaviour | Coordinates activities around learner questions and goals |
| Planning | Determines activities within a structured workflow |
| Tool use | Invokes learning tools through MCP |
| Knowledge retrieval | Retrieves relevant study passages |
| State management | Maintains information across workflow stages |
| Evaluation | Evaluates learner responses |
| Adaptation | Adjusts subsequent activities based on performance |
| Recommendations | Suggests next learning activities |
| Observability | Records structured traces and selected decisions |
| Human oversight | Requires learner participation in assessment and progression |

Mariposa uses controlled autonomy rather than unrestricted autonomous execution.

## Model Context Protocol Integration

The architecture includes both an MCP client and an MCP learning tools server.

```mermaid
flowchart LR
    M["Mariposa Agent"] <--> C["MCP Client"]
    C <--> S["MCP Server"]
    S --> T1["search_study_resources"]
    S --> T2["retrieve_passages"]
    S --> T3["generate_assessment"]
    S --> T4["recommend_activity"]
    classDef agent fill:#7951ac,color:#ffffff,stroke:#583780
    classDef tool fill:#e8f1fb,color:#23476c,stroke:#7299c1
    class M agent
    class C,S,T1,T2,T3,T4 tool
```

| Tool | Purpose |
|---|---|
| `search_study_resources` | Search available study resources |
| `retrieve_passages` | Retrieve relevant passages for grounded learning |
| `generate_assessment` | Generate comprehension assessment activities |
| `recommend_activity` | Recommend subsequent learning activities |

The learning workflow invokes MCP tools for passage retrieval, assessment generation and activity recommendations. MCP supports local standard input/output communication and configurable streamable HTTP transport.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Backend | FastAPI |
| Agent orchestration | LangGraph |
| Tool integration | Model Context Protocol |
| Model integration | Optional, off for the championship |
| Frontend | HTML, CSS, JavaScript |
| HTTP communication | HTTPX |
| PDF processing | PyPDF |
| Web content processing | Beautiful Soup |
| Image processing | Pillow |
| Image text extraction | Tesseract OCR |
| Academic discovery | arXiv API |
| Session storage | SQLite |
| Browser storage | IndexedDB and LocalStorage |
| Application server | Uvicorn |
| Deployment | Render |
| Version control | Git and GitHub |

## Getting Started

### Prerequisites

Python 3.13, Git, pip, and Tesseract OCR for image text extraction. No model credentials are required.

### 1. Clone the Repository

```bash
git clone https://github.com/marynjuguna92/bakuli-ai-study-studio.git
cd bakuli-ai-study-studio
```

The repository must be accessible to the user cloning it.

### 2. Create a Virtual Environment

macOS and Linux:

```bash
python3.13 -m venv .venv
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Keep optional integrations disabled

Leave all listed variables unset for the championship, including BAKULI_ALLOW_URL_IMPORT and BRAVE_SEARCH_API_KEY. The following settings are for future development.

| Variable | Purpose |
|---|---|
| `OPENAI_API_KEY` | Enables model-generated learning responses and meaning-based recall feedback |
| `BAKULI_RECALL_MODEL` | Optional installed Ollama model name. With Ollama running locally, overrides OpenAI for recall only. Without an available model, recall uses ungraded source review. |
| `AURA_MODEL` | Defaults to gpt-4o-mini when unset. Confirm the host setting before evaluating. |
| `AURA_MCP_URL` | Optional remote MCP endpoint |
| `AURA_DATA_PATH` | SQLite file, default data/mimi.sqlite3 |

The legacy environment variable names listed above are retained for compatibility.

The pilot is designed for zero inference spend. Monitor host quotas separately.
Opening an original study link navigates the browser. Server-side URL ingestion
returns HTTP 403 by default.

### 5. Run the Application

```bash
uvicorn bakuli.app:app --reload
```

Open http://127.0.0.1:8000 in your browser.

### 6. Verify Application Health

Visit http://127.0.0.1:8000/api/health.

### Pilot release safeguards

Read [Pilot security and publication](docs/PILOT_SECURITY.md) before deploying.
The [public file list](PUBLIC_FILES.txt) describes the proposed release snapshot.
Rate and concurrency limits apply per process. Configure hosting controls and
provider budgets separately. Run the offline suite with `python -B -m unittest discover -s tests -v`.

### Live Deployment

[Launch BAKULI AI STUDY STUDIO](https://bakuli.onrender.com/)

## Project Structure

```text
bakuli-ai-study-studio/
├── bakuli/
│   ├── agent.py
│   ├── app.py
│   ├── discovery.py
│   ├── grounding.py
│   ├── limits.py
│   ├── public_web.py
│   ├── learning_tools.py
│   ├── materials.py
│   ├── observability.py
│   ├── recall.py
│   ├── storage.py
│   ├── text.py
│   ├── tools.py
│   └── static/
│       ├── index.html
│       ├── style.css
│       ├── app.js
│       ├── discovery.js
│       ├── memory.js
│       ├── notes.js
│       ├── recall.js
│       └── workspace-memory.js
├── docs/
├── scripts/
├── tests/
├── PUBLIC_FILES.txt
├── requirements.txt
├── render.yaml
└── README.md
```

| File | Responsibility |
|---|---|
| `agent.py` | LangGraph orchestration and learning state |
| `app.py` | FastAPI application and endpoints |
| `tools.py` | MCP learning tools server |
| `materials.py` | Material ingestion and text extraction |
| `discovery.py` | Academic research discovery |
| `learning_tools.py` | Supporting learning utilities |
| `recall.py` | Active recall functionality |
| `storage.py` | Server-side session persistence |
| `observability.py` | Observability functionality |
| `text.py` | Text processing utilities |
| `static/` | Frontend and browser-based learning functionality |
| `docs/` | Project requirements, architecture and development documentation |
| `skills/` | Project-specific development guides |
| `render.yaml` | Cloud deployment configuration |

## Responsible AI and Governance

Responsible AI is a core design consideration for BAKULI.

### Source Grounding

Mariposa retrieves relevant information from available study materials to support explanations. Grounding helps reduce unsupported responses but does not eliminate inaccuracies.

### Human Agency

Learners remain responsible for educational decisions. Mariposa supports learning rather than replacing independent thinking.

### Controlled Autonomy

Agent activities operate within defined educational workflows, without unrestricted autonomous access to external systems or independent execution of consequential actions.

### Transparency and Observability

Structured traces provide visibility into selected agent decisions, learning activities and tool interactions.

### Privacy and Data Management

Use only non-sensitive study material. This browser saves documents, notes, drafts, answers and feedback. Removing a library item leaves separate progress records. Server sessions can contain study passages, questions and activity. They expire 24 hours after their last write, with physical cleanup on later database access.

When enabled, OpenAI can receive questions, study excerpts and written recall answers. Configured Ollama handles recall instead of OpenAI for that step. A remote MCP service may receive the full extracted material and relevant progress. Search providers receive search terms. Deleting a library item does not erase server sessions or external provider records.

Future development will strengthen data protection, user isolation, access controls, retention policies and learner control.

### Educational Reliability

BAKULI is an educational support tool. AI-generated explanations, assessments and recommendations may contain errors. Verify important information against credible educational sources.

## Evaluation

The December 2026 hosted run completed 10/10 scripted workflows on an older
build. The hardened local candidate passed the same ten scenario types using
local MCP. These are repeated scenarios. No paid evaluation has run.

| Local check | Result |
| --- | --- |
| Python 3.13.16 and 3.14.3 | 68/68 on each, including 27/27 security and privacy checks |
| JavaScript and Chrome | 3/3 functional tests and 14/14 browser workflows |
| Planning and malformed MCP responses | 11/11 decisions and 13/13 safe rejections |
| Grounding | 6/6 retrieval and 11/11 simulated explanation cases |
| Recall | 9/9 offline fallbacks, 0/9 graded, semantic accuracy unknown |

The learner chooses the next action. A plan never launches itself. The 70%
threshold and suggested durations are heuristics. These checks cannot establish
general factual accuracy, learning gains or production readiness.

See [local evaluation methods and results](docs/PHASE2_EVALUATION.md) for the
synthetic cases, expected decisions and reproducible commands. All ten local
workflow cases completed. All nine offline recall examples returned ungraded
self-review. Live semantic grading accuracy remains unknown.

Mariposa checks retrieved passages against stored text. The optional model
path verifies source quotations and screens generated claims for common inconsistencies. These
heuristics can miss misleading claims and reject valid paraphrases. When
support is weak, Mariposa shows original excerpts or asks for a better question.
Study plans require learner action. Timing and score thresholds are provisional.

| Evaluation Area | Evaluation Objective |
|---|---|
| Material ingestion | Verify supported materials are processed correctly |
| Retrieval relevance | Assess relevance of retrieved passages |
| Source grounding | Evaluate whether explanations are supported by material |
| Context understanding | Assess relevance to selected learning material |
| MCP execution | Verify successful learning tool invocation |
| Assessment quality | Evaluate question relevance and clarity |
| Feedback quality | Assess feedback against learner responses |
| Learning adaptation | Verify activities reflect learner performance |
| Academic discovery | Evaluate relevance of research results |
| Study memory | Verify supported browser persistence |
| Agent transparency | Verify structured execution traces |
| Error handling | Assess behaviour when inputs, tools or services fail |
| Responsible AI | Evaluate reliability, privacy risks and workflow boundaries |

This framework describes evaluation objectives rather than independently verified performance results. Quantitative evaluation, expanded test coverage and production-level reliability assessments remain development priorities.

## Current Limitations

BAKULI is an early-stage working prototype, not a production-ready educational SaaS platform.

- Academic discovery is primarily limited to arXiv.
- General-purpose web search is not yet integrated.
- Multi-turn conversational memory is limited.
- Persistent study memory is primarily browser-based.
- Cross-device synchronisation is not yet implemented.
- Production-grade multi-user authentication and data isolation are not yet implemented.
- Model-generated responses may contain inaccuracies.
- External model and research services depend on connectivity.
- Full offline AI inference is not currently supported.
- Comprehensive automated evaluation and production security testing remain priorities.

## Development Roadmap

```mermaid
flowchart TD
    P1["PHASE 1: Working Prototype"]
    P2["PHASE 2: Expanded Learning Intelligence"]
    P3["PHASE 3: Scalable Learning Platform"]
    P4["PHASE 4: Inclusive and Accessible Education"]
    P1 --> P2 --> P3 --> P4
    P1 --- A["Agentic Learning, MCP, Assessments, Study Workspace"]
    P2 --- B["Tavily Web Search, Enhanced Memory, Agent Evaluation"]
    P3 --- C["Multi-user Accounts, Cloud Memory, Multilingual Support"]
    P4 --- D["Low-bandwidth Learning, Offline Workflows, On-device AI"]
    classDef current fill:#e9f5ed,color:#235c3c,stroke:#6da982
    classDef future fill:#f3edf9,color:#583780,stroke:#9675bd
    class P1,A current
    class P2,P3,P4,B,C,D future
```

### Phase 1: Working Prototype

- [x] Agentic learning workflow.
- [x] LangGraph orchestration.
- [x] MCP client and server integration.
- [x] Document-grounded learning.
- [x] Adaptive assessments.
- [x] Active recall functionality.
- [x] Academic resource discovery.
- [x] Study workspace.
- [x] Browser-based study memory.
- [x] Structured agent execution traces.
- [x] Earlier hosted prototype. The current release candidate remains local.

### Future product research

- [ ] General-purpose web search through Tavily.
- [ ] Enhanced multi-turn conversational memory.
- [ ] Intelligent knowledge source selection.
- [ ] Improved learning personalisation.
- [ ] Source credibility assessment.
- [ ] Expanded agent evaluation.
- [x] Local automated regression testing.
- [ ] Enhanced security and governance mechanisms.

### Phase 3: Scalable Learning Platform

- [ ] Multi-user authentication.
- [ ] Secure user-specific cloud storage.
- [ ] Cross-device synchronisation.
- [ ] Persistent personalised learning profiles.
- [ ] Expanded educational integrations.
- [ ] Multilingual learning support.
- [ ] Production-level monitoring and reliability.
- [ ] SaaS platform development.

### Phase 4: Inclusive and Accessible Education

- [ ] Low-bandwidth optimisation.
- [ ] Offline-capable learning workflows.
- [ ] Exploration of on-device AI inference.
- [ ] Accessible educational interfaces.
- [ ] Localised learning experiences.
- [ ] Educational accessibility for underserved and remote communities.

## Long-Term Vision

BAKULI envisions a future where access to personalised, high-quality learning support is not determined by geographical location, financial resources or internet connectivity.

The long-term objective is to develop accessible, responsible and adaptive AI learning systems that empower learners to pursue education independently, particularly in underserved and remote communities.

BAKULI aims to explore how agentic AI, offline-capable technologies and responsible engineering can contribute to more inclusive educational opportunities.

Technology should expand educational opportunity, not deepen existing inequalities.

## Developer

**Mary Njuguna**

AI Engineer | Full-Stack Software Developer | AI Innovator

BAKULI brings together my interests in agentic AI engineering, responsible AI, AI governance and educational accessibility.

My motivation for developing Mariposa is rooted in the belief that AI should empower people to learn independently, develop meaningful skills and access opportunities regardless of their circumstances.

[GitHub Profile](https://github.com/marynjuguna92)

---

**Developed for the AI Agent Championship | January 2027**

**BAKULI AI STUDY STUDIO**

Powered by Mariposa.

Understand. Practise. Evaluate. Adapt.

## Public documentation and historical evidence

[Agent card](docs/AGENT_CARD.md) | [Architecture](docs/ARCHITECTURE_BASELINE.md) | [Governance](docs/GOVERNANCE_EVALUATION.md) | [Roadmap](docs/ROADMAP.md) | [Report](docs/evaluation/AGENT_RELIABILITY_REPORT.md) | [Evidence](docs/evaluation/LOCAL_TEST_EVIDENCE.md)

<details><summary>Historical public version only. Earlier claims and instructions are superseded above.</summary>

# BAKULI AI STUDY STUDIO

**An agentic AI learning workspace powered by Mariposa.**

![Status](https://img.shields.io/badge/Status-Working%20Prototype-blue)
![Python](https://img.shields.io/badge/Python-3.14-blue)
![Framework](https://img.shields.io/badge/Framework-FastAPI-green)
![Orchestration](https://img.shields.io/badge/Orchestration-LangGraph-purple)
![Protocol](https://img.shields.io/badge/Integration-MCP-orange)
![Evaluation](https://img.shields.io/badge/Agent%20Evaluation-10%2F10%20Passed-green)

## Overview

BAKULI AI STUDY STUDIO is a learner-focused, agentic AI learning platform designed to connect study materials, guided explanations, conceptual practice, active recall, research discovery and learning progress within one workspace.

At the centre of the platform is **Mariposa**, an AI learning agent that uses source evidence, specialised tools and controlled workflow decisions to guide learners through their study materials.

Rather than providing explanations alone, Mariposa helps learners practise concepts, review incorrect answers and identify appropriate next learning activities.

**Live application:** [Explore BAKULI AI STUDY STUDIO](https://bakuli.onrender.com)

The application is a working prototype hosted on Render's free tier. Initial requests may experience a service cold start.

## The Problem

Learners often navigate multiple documents, research platforms, note-taking applications and AI tools while studying.

This fragmented experience can create additional effort when moving between understanding a concept, practising it, reviewing mistakes and organising learning materials.

BAKULI brings these activities together through a document-centred learning workspace.

## Core Features

| Feature | Description |
|---|---|
| Intelligent reading desk | Read study materials alongside guided learning activities. |
| Source-based explanations | Retrieve relevant passages to support concept explanations. |
| Guided practice | Generate conceptual questions from selected study materials. |
| Adaptive review | Retrieve additional evidence following an incorrect answer. |
| Study planning | Recommend next activities based on learning goals and supplied progress. |
| Active recall | Compare learner-generated explanations with source ideas. |
| Document notes | Create, edit and revise using saved study notes. |
| Research discovery | Discover relevant academic resources through arXiv and supported search integrations. |
| Learning memory | Restore saved materials, notes, drafts and progress on the current browser. |
| Agent observability | Record tool activity, execution outcomes and process-local performance information. |

## Meet Mariposa

Mariposa operates as one orchestrated learning agent with specialised tools.

The agent uses explicit workflow routing rules to select appropriate actions based on the learner's goal, source material and submitted answers.

### Agent Workflow

```mermaid
flowchart TD
    A[Learner selects source and goal] --> B[Mariposa]
    B --> C[Retrieve relevant passages]
    C --> D{Learning goal}
    D -->|Understand| E[Source-based explanation]
    D -->|Practice| F[Generate assessment]
    D -->|Plan| G[Recommend activity]
    F --> H[Learner submits answer]
    H --> I{Answer evaluation}
    I -->|Correct| G
    I -->|Incorrect| J[Retrieve additional evidence]
    J --> K[Guided review]
    K --> G
    E --> L[Learner reviews outcome]
    G --> L
```

Active recall and resource discovery are additional learner-initiated workflows.

### Model Context Protocol

Mariposa integrates with specialised learning tools through the Model Context Protocol (MCP).

| MCP tool | Responsibility |
|---|---|
| `retrieve_passages` | Retrieve relevant source evidence. |
| `generate_assessment` | Generate conceptual practice questions. |
| `recommend_activity` | Recommend appropriate next learning activities. |
| `search_study_resources` | Discover relevant study resources. |

The default MCP connection uses stdio. A separate HTTP MCP service is also supported.

## System Architecture

```mermaid
flowchart TD
    A[Learner] --> B[Web Study Studio]
    B --> C[FastAPI Backend]
    C --> D[LangGraph Orchestration]
    D --> E[MCP Client]
    E --> F[MCP Tool Server]
    F --> G[Source Retrieval]
    F --> H[Assessment Generation]
    F --> I[Activity Recommendation]
    F --> J[Resource Discovery]
    D -. Optional model assistance .-> K[OpenAI]
    C --> L[(SQLite Workflow Sessions)]
    B --> M[(Browser Local Storage)]
    J --> N[arXiv / Optional Brave Search]
```

## Technology Stack

| Layer | Technology |
|---|---|
| Frontend | HTML, CSS, JavaScript |
| Backend | Python, FastAPI |
| Agent orchestration | LangGraph |
| Tool integration | Model Context Protocol |
| Optional language model | OpenAI |
| Server-side persistence | SQLite |
| Browser persistence | IndexedDB, localStorage |
| Academic discovery | arXiv |
| Optional web discovery | Brave Search |
| Document processing | pypdf, BeautifulSoup, Pillow, optional Tesseract |
| Deployment | Render |
| Version control | Git and GitHub |

## Agent Evaluation and Reliability

Mariposa was evaluated through predefined end-to-end learning workflow scenarios in both local and hosted environments.

### Agent Task Execution Success Rate

| Environment | Passed | Total | Observed success rate |
|---|---:|---:|---:|
| Hosted prototype | 10 | 10 | 100% |
| Local environment | 10 | 10 | 100% |

**Evaluation date:** 29 December 2026

The evaluation covered source retrieval, explanation generation, assessment, answer evaluation, guided review, recommendations, active recall and handling an unrelated question.

### Supporting Functional Tests

| Test suite | Passed | Failed |
|---|---:|---:|
| Python functional tests | 28 | 0 |
| Browser-memory tests | 3 | 0 |
| Total | 31 | 0 |

**Functional testing date:** 28 December 2026

### Hosted Execution Time

| Metric | Recorded value |
|---|---:|
| Mean elapsed task time | 16.13 seconds |
| Minimum elapsed task time | 8.21 seconds |
| Maximum elapsed task time | 32.98 seconds |

The local and hosted evaluations used the same ten predefined scenarios.

The reported success rates apply to the specified acceptance checks. They do not establish universal factual accuracy, educational effectiveness or production reliability.

Elapsed task times include applicable material creation, answer requests, network communication and possible service warm-up.

### Evaluation Evidence

- [Agent Reliability Evaluation Report](docs/evaluation/AGENT_RELIABILITY_REPORT.md)
- [Hosted Reliability Results](docs/evaluation/LIVE_RELIABILITY_RESULTS.json)
- [Local Reliability Results](docs/evaluation/LOCAL_RELIABILITY_RESULTS.json)
- [Local Functional Test Evidence](docs/evaluation/LOCAL_TEST_EVIDENCE.md)

The recorded evaluation results are publicly available. The original automated evaluation scripts and functional test suites are not currently distributed in this repository.

## Responsible AI and Agent Governance

BAKULI AI STUDY STUDIO follows an iterative approach to responsible agentic AI development.

Key principles include:

- Controlled agent autonomy.
- Human oversight and learner control.
- Transparent agent capabilities and limitations.
- Source-based learning.
- Privacy-conscious development.
- Evidence-based evaluation.
- Secure development practices.

Mariposa operates within defined learning workflows. Learners retain control over their study materials, learning activities, submitted answers and decisions to save discovered resources.

### Governance Documentation

- [Mariposa AI Agent Card](docs/AGENT_CARD.md)
- [Governance and Evaluation](docs/GOVERNANCE_EVALUATION.md)
- [Architecture Baseline](docs/ARCHITECTURE_BASELINE.md)
- [Product Roadmap](docs/ROADMAP.md)

## Getting Started

### Prerequisites

- Python 3.14
- Git
- A modern web browser
- Tesseract OCR, optionally required for image text extraction

On macOS, Tesseract can be installed using Homebrew:

```bash
brew install tesseract
```

### Installation

Clone the repository:

```bash
git clone https://github.com/marynjuguna92/bakuli-ai-study-studio.git
cd bakuli-ai-study-studio
```

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

Start the application:

```bash
python -m uvicorn bakuli.app:app --reload
```

Open http://127.0.0.1:8000 in your browser.

Select **Try sample material** and ask:

> How does retrieval work?

Explore the available learning goals, practice activities and recommendations.

## Environment Configuration

The application supports deterministic source-based learning without requiring a language model account.

Optional environment variables provide additional integrations and configuration.

| Variable | Purpose | Required |
|---|---|---|
| `OPENAI_API_KEY` | Enable optional OpenAI model assistance | No |
| `AURA_MODEL` | Select the OpenAI model | No |
| `AURA_MCP_URL` | Connect to a separate HTTP MCP service | No |
| `AURA_DATA_PATH` | Configure workflow session storage | No |
| `BRAVE_SEARCH_API_KEY` | Enable optional Brave web discovery | No |

The `AURA_` variable names are retained for compatibility with the existing application configuration.

Never commit API keys, credentials or environment files to version control.

When external model assistance is enabled, learner questions and relevant source passages may be transmitted to the model provider.

### Running a Separate MCP Service

Start the MCP server:

```bash
python -m bakuli.tools --http --port 8001
```

In a separate terminal, start the application:

```bash
AURA_MCP_URL=http://127.0.0.1:8001/mcp python -m uvicorn bakuli.app:app --port 8000
```

The separate HTTP MCP service is intended for local development and demonstration.

## Supported Study Materials

BAKULI supports:

- Plain-text documents.
- Text-based PDF documents.
- PNG and JPEG images with optional OCR.
- Supported HTML and plain-text web pages.
- Saved document notes.
- Selected research discovery results.

Scanned PDF pages may require conversion into supported images for OCR processing.

Research summaries are not substitutes for complete research papers. Learners should review original sources.

## Data Handling and Learning Memory

The browser stores library materials, document notes, drafts and learning progress on the current device.

Server-side workflow sessions use SQLite, with a configured expiry of 24 hours.

Expired sessions are cleaned up during subsequent storage access. Removing a browser library item does not immediately remove existing server-side workflow sessions.

Clearing browser storage may permanently remove locally saved learning materials and progress.

The current prototype does not provide account-based isolation, cross-device synchronisation or production-grade privacy guarantees.

Users should avoid uploading confidential, sensitive or unauthorised study materials.

## Observability

The application exposes:

| Endpoint | Purpose |
|---|---|
| `/api/health` | Application process health |
| `/api/performance` | Process-local route timing and error counts |

Mariposa also records tool activity to support workflow inspection and evaluation.

Process-local measurements are not equivalent to production monitoring or service-level guarantees.

## Repository Structure

```text
bakuli-ai-study-studio/
├── bakuli/
│   ├── agent.py
│   ├── app.py
│   ├── discovery.py
│   ├── learning_tools.py
│   ├── materials.py
│   ├── observability.py
│   ├── recall.py
│   ├── storage.py
│   ├── text.py
│   ├── tools.py
│   └── static/
├── docs/
│   ├── AGENT_CARD.md
│   ├── ARCHITECTURE_BASELINE.md
│   ├── GOVERNANCE_EVALUATION.md
│   ├── ROADMAP.md
│   └── evaluation/
│       ├── AGENT_RELIABILITY_REPORT.md
│       ├── LIVE_RELIABILITY_RESULTS.json
│       ├── LOCAL_RELIABILITY_RESULTS.json
│       └── LOCAL_TEST_EVIDENCE.md
├── .gitignore
├── .python-version
├── README.md
├── render.yaml
└── requirements.txt
```

## Current Limitations

- The prototype uses controlled, rule-based agent workflow decisions.
- Generated explanations require learner review.
- Source extraction and retrieval may be incomplete.
- Active recall comparison does not establish academic mastery.
- Resource discovery depends on source and service availability.
- Browser-based learning memory does not synchronise across devices.
- Hosted response times may vary.
- Production security, scalability and concurrent usage capacity require further validation.
- Cost per completed agent task has not yet been measured.
- Educational effectiveness and commercial demand remain unvalidated.

## Product Roadmap

Future development priorities include:

- Enhanced conversational memory.
- Expanded research and web discovery.
- Secure multi-user accounts.
- Cross-device learning synchronisation.
- Broader agent reliability and safety evaluation.
- Independent learner validation.
- Institutional learning integrations.
- Multilingual learning support.
- Low-bandwidth and offline learning capabilities.

See the [Product Roadmap](docs/ROADMAP.md) for additional information.

## Product Vision

BAKULI AI STUDY STUDIO aims to make guided, personalised learning more accessible by developing responsible AI systems that support learners throughout their educational journeys.

The long-term vision includes supporting underserved and marginalised communities, including learners in environments with limited internet connectivity and access to educational resources.

## Developer

**Mary Njuguna**

AI Engineer | Agentic AI Developer | AI Innovator

Microsoft Certified: Azure AI Engineer Associate

[GitHub](https://github.com/marynjuguna92)

## Project Status

BAKULI AI STUDY STUDIO is an actively developed working prototype.

Formal trademark clearance has not yet been verified.

---

**BAKULI AI STUDY STUDIO | Powered by Mariposa | Developed by Mary Njuguna**

</details>
