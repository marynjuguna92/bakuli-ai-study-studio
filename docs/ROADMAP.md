# Release roadmap

Freeze features through submission. Check the reviewed revision, deployment
settings and usage allowances before release. Rehearse on Render using the
sample and synthetic materials. Keep model evaluation separate from submission.
Review network controls before any future URL import opt-in.

Account isolation, durable storage, broader accessibility testing, independent
learner studies and distributed quotas remain future work.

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

# Bakuli AI Study Studio — Roadmap

## Sprint 0: Project setup
- Create dedicated ChatGPT Project and add project instructions.
- Establish project folder and source-of-truth documents.
- Confirm championship rules, deadline and deliverables.
- Confirm repository and development environment.

## Sprint 1: Championship MVP
- Freeze the golden path.
- Build the web interface and sample material flow.
- Implement ingestion and retrieval.
- Implement LangGraph workflow.
- Add genuine MCP integration.
- Implement quiz, feedback and next-step recommendation.
- Add basic evaluation, traceability and approval boundary.
- Deploy or prepare a stable demo.
- Prepare pitch and demonstration materials.

## Sprint 2: Product foundations
- Validate with real learners.
- Strengthen authentication and multi-user isolation.
- Improve learner profiles and progress history.
- Expand knowledge-source handling.
- Add more robust evaluations and monitoring.
- Improve accessibility and low-bandwidth performance.

## Sprint 3: Offline-first research and prototype
- Define target device and connectivity constraints.
- Select content-pack format and local storage approach.
- Prototype offline access to cached learning materials.
- Prototype offline quizzes and progress capture.
- Evaluate local model feasibility on realistic hardware.
- Design secure synchronisation and conflict handling.

## Sprint 4: SaaS maturity
- Tenant isolation and account management.
- Usage limits and cost controls.
- Admin and support workflows.
- Privacy controls, retention and export.
- Reliability, observability and security testing.
- Pricing and sustainability research.

## Roadmap rule
Do not promote a future capability into the current sprint without explicitly changing scope, acceptance criteria and delivery risk.


</details>
