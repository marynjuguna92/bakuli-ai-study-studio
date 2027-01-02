# Architecture of the championship candidate

One FastAPI application serves the browser and runs a LangGraph workflow.
Learning starts with MCP retrieval. The agent checks IDs and extracted text
against the stored source, then generates or quotes evidence. A plan requests
a recommendation. Practice requests two questions. An incorrect submission
triggers retrieval before the next recommendation. The learner chooses when
to continue. The browser ignores outdated lesson results after a material change.

Active recall uses separate start and answer endpoints. It retrieves evidence,
hides it until submission and shows the source for comparison. Only optional
model configurations request contextual verdicts. Invalid evidence, unavailable models or timeouts lead to ungraded
self-review. Local Ollama takes precedence for recall only. Discovery runs
through a separate MCP tool. Local stdio is the default. Remote MCP can receive
full study text. SQLite holds temporary sessions. IndexedDB and localStorage
retain device-local state. There is no account-based sync or tenant isolation.

**Championship configuration** — LangGraph coordinates local stdio MCP tools.
Mariposa selects cited source excerpts, builds rule-based quizzes and recommends
the next activity. Recall is ungraded self-review. OpenAI, Ollama, remote MCP
and paid search are off. No model downloads or startup are needed. Live semantic
evaluation is deferred until after submission. Web page import is disabled.
Learners can search arXiv, open external links and save summaries. Search sends
the topic to arXiv and may fall back to curated resources.

## Current local evidence

| Measure | Observed |
| --- | --- |
| Python 3.13.16 and 3.14.3 | 68/68 each including 27/27 security and privacy tests |
| Node and headless Chrome | 3/3 functional tests and 14/14 browser workflows |
| Scripted local workflows | 10/10 with local tools |
| Planning | 11/11 decisions and 13/13 malformed MCP response rejections |
| Grounding | 6/6 retrieval and 11/11 simulated quotation and claim checks |
| Contextual recall | 9/9 offline self-reviews, 0/9 graded, accuracy undefined |

The older hosted 10/10 run used the same scenario types. Do not aggregate
these results. Live grading and generation quality remain unverified. Text
checks can miss unsupported claims or reject valid paraphrases. The learner
retains control of the next action. No validated learning gains or production
readiness are claimed. Browser data can persist, server storage is temporary,
accounts are absent and rate limits apply per process.

[Methods](PHASE2_EVALUATION.md) · [Security](PILOT_SECURITY.md)

<details><summary>Historical public version only. Earlier claims and instructions are superseded above.</summary>

# Bakuli AI Study Studio — Architecture Baseline

## Confirmed
- Web interface.
- Cloud hosting direction.
- LangGraph orchestration.
- Provider-flexible LLM approach.
- Uploaded materials, notes and research as knowledge sources.
- MCP strategy includes both client and server capabilities.
- Controlled autonomy with human oversight.

## Proposed logical architecture
```text
Learner
  |
  v
Bakuli AI Study Studio Web UI
  |
  v
Application/API layer
  |
  +--> Identity / session boundary
  |
  +--> Knowledge ingestion
  |      +--> file validation
  |      +--> text extraction / chunking
  |      +--> embeddings / indexing
  |
  +--> LangGraph workflow (Mariposa)
         +--> understand learner request
         +--> retrieve relevant knowledge
         +--> formulate grounded explanation
         +--> create assessment
         +--> evaluate learner response
         +--> recommend next activity
         +--> approval gate for consequential actions
         |
         +--> LLM provider adapter
         +--> MCP client / approved MCP tools
         +--> activity and audit events
  |
  +--> Data layer
         +--> learner/session data
         +--> source metadata and retrieval index
         +--> progress and evaluation records
```

## Design boundaries
- Keep UI, orchestration, model-provider integration, retrieval and tool adapters separate.
- Do not let the model directly access arbitrary files, secrets or unrestricted network tools.
- Define schemas for tool inputs and outputs.
- Validate tool arguments before execution.
- Keep a record of which source passages informed a learning response.
- Make agent state and stop conditions explicit.
- Separate user-visible learning history from security/audit events.
- Use per-user access checks before retrieving or writing learner data.

## Technology choices: confirmed vs proposed
| Component | Status |
|---|---|
| LangGraph | Confirmed |
| MCP client and server direction | Confirmed |
| Web UI | Confirmed |
| Cloud hosting | Confirmed direction |
| Provider-agnostic LLM adapter | Confirmed requirement |
| Python backend | Proposed; confirm in implementation |
| HTML/CSS/JavaScript frontend | Preferred working approach; confirm project setup |
| PostgreSQL | Candidate, not yet confirmed |
| Vector database / vector extension | Candidate, not yet confirmed |
| Specific cloud host | Open |
| Specific embedding model | Open |
| Authentication provider | Open |

## Offline-first architecture considerations
Design future interfaces so that content and progress can be cached and synchronised later:
- stable IDs for learning objects and activities;
- explicit `updated_at` / version metadata;
- sync queue and retry semantics;
- conflict-resolution policy;
- local encrypted storage where appropriate;
- clear user consent for sync;
- avoid coupling core learning logic to a permanently available remote service.

Do not build this full subsystem in the championship sprint. Avoid architecture choices that make it unnecessarily impossible later.

## Security and privacy baseline
- Keep secrets in environment variables or a secrets manager, never in source control.
- Validate uploads and restrict file types and sizes.
- Treat uploaded content and retrieved text as untrusted data, not system instructions.
- Prevent prompt injection from retrieved documents from changing tool permissions or system rules.
- Apply least privilege to MCP tools.
- Require approval before external writes or other consequential actions.
- Do not log raw sensitive document contents unnecessarily.


</details>
