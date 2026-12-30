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