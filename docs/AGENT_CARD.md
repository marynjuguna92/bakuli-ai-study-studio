# Mariposa | Championship agent card

Mariposa helps self-directed learners study selected material. A learner chooses
explanation, practice, planning or recall. LangGraph routes retrieval, assessment,
review and recommendation through MCP. Discovery is separately requested.
The learner decides whether to save resources, submit an answer, record a
reflection or begin the suggested activity. The agent does not award academic
grades or start recommended activities automatically.

OpenAI can generate explanations, quizzes and contextual recall feedback.
An installed Ollama model can handle recall instead. Evidence IDs are checked.
Without a valid grade, Mariposa offers source-guided self-review. Direct excerpts
are separate from AI explanations. Optional providers can receive learner text.
Remote MCP may receive whole study materials. Do not upload confidential content.
Costs depend on provider settings and actual usage. No live per-task cost was measured.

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

# Mariposa | AI Agent Card

**Product:** BAKULI AI STUDY STUDIO  
**Agent:** Mariposa  
**Developer:** Mary Njuguna  
**Release status:** Working hosted prototype  
**Last updated:** 30 December 2026  
**Live application:** https://bakuli.onrender.com

## 1. Purpose and Defined Task

Mariposa is an agentic AI learning companion designed to help learners understand their study materials, practise concepts, evaluate their understanding and identify appropriate next learning activities.

The agent supports guided, source-based learning while maintaining learner control throughout the workflow.

## 2. Agent Triggers

Mariposa is activated when a learner:

- Selects or uploads study material.
- Asks a question about a selected source.
- Chooses a learning goal or practice activity.
- Submits an answer for evaluation.
- Initiates an active recall activity.
- Searches for learning resources.

## 3. Agent Workflow

1. Receive the learner's goal and selected source.
2. Retrieve relevant passages through MCP tools.
3. Generate a source-based explanation.
4. Generate conceptual assessments when practice is requested.
5. Evaluate the learner's submitted answer.
6. Retrieve additional evidence when an incorrect answer requires review.
7. Recommend an appropriate next learning activity.
8. Allow the learner to continue or stop.

Resource discovery is separately initiated by the learner.

## 4. Architecture and Integrations

| Component | Responsibility |
|---|---|
| FastAPI | Application backend and API endpoints |
| LangGraph | Agent workflow orchestration and conditional routing |
| Model Context Protocol (MCP) | Integration with specialised learning tools |
| OpenAI | Optional model-assisted explanations |
| SQLite | Server-side workflow session persistence |
| IndexedDB and localStorage | Device-local learning data |
| arXiv | Academic resource discovery |

Mariposa operates as one orchestrated agent with specialised tools, rather than a collection of independent autonomous agents.

### MCP Tools

- `retrieve_passages`
- `generate_assessment`
- `recommend_activity`
- `search_study_resources`

## 5. Supported Data Sources

- User-provided text
- PDF documents
- Supported images
- Supported web pages
- Saved study notes
- Selected research discovery results

Image text extraction depends on OCR availability. Research discovery summaries should not be interpreted as complete research papers.

## 6. Autonomy and Decision-Making

Mariposa operates within a controlled autonomy model.

Workflow decisions are guided by the learner's selected goal, available source evidence, submitted answers and prior progress provided to the workflow.

The agent uses explicit routing rules to determine appropriate actions. It does not independently pursue unrestricted objectives.

## 7. Human Oversight

Learners retain control over:

- Material selection and uploads.
- Learning goals and activities.
- Submitted answers.
- Saving discovered resources.
- Reviewing explanations and source evidence.
- Continuing or ending learning sessions.

Active recall comparison provides a reflection aid rather than a formal academic grade.

## 8. Agent Capability Evaluation

**Evaluation date:** 29 December 2026

**Primary metric:** Agent Task Execution Success Rate

Task Execution Success Rate = (Passed Tasks / Total Attempted Tasks) × 100

| Evaluation environment | Passed | Total | Observed pass rate |
|---|---:|---:|---:|
| Hosted prototype | 10 | 10 | 100% |
| Local environment | 10 | 10 | 100% |

### Evaluated Capabilities

| Scenario | Hosted result |
|---|---|
| Explain retrieval | Pass |
| Explain spaced practice | Pass |
| Explain osmosis | Pass |
| Plan revision | Pass |
| Practice with a correct answer | Pass |
| Practice with an incorrect answer | Pass |
| Practice osmosis | Pass |
| Handle an unrelated question | Pass |
| Active recall | Pass |
| Plan using prior progress | Pass |

The hosted evaluation recorded a mean elapsed task time of 16.13 seconds, with a range of 8.21 to 32.98 seconds.

### Additional Functional Testing

Functional tests recorded on 28 December 2026:

- Python functional tests: 28 passed, 0 failed.
- Browser-memory tests: 3 passed, 0 failed.

### Evaluation Scope

The reliability evaluation used ten predefined scenarios and synthetic study excerpts. Each scenario passed when all specified acceptance checks were satisfied.

The local and hosted evaluations used the same scenarios and do not represent twenty independent test cases.

The observed results demonstrate tested workflow capabilities. They do not establish universal factual accuracy, educational effectiveness, production capacity or independent learner satisfaction.

## 9. Failure Handling and Uncertainty

- Missing source evidence should be acknowledged.
- Tool failures are reported.
- Unrelated questions should not produce unsupported source-based answers.
- Optional model assistance can be replaced by deterministic source-based processing.
- Resource discovery may return labelled fallback results or no matching results.

Learners should review generated explanations against their original study materials.

## 10. Privacy and Data Handling

Library items, notes, progress and drafts are stored in the current browser.

Server-side workflow sessions use SQLite with a configured expiry of 24 hours.

Deleting a browser library item does not immediately delete existing server-side workflow sessions.

When optional external model assistance is enabled, relevant source passages and learner questions may be transmitted to the model provider.

Users should avoid uploading confidential, sensitive or unauthorised study materials.

Account-based isolation, cross-device synchronisation and production-grade privacy validation are not yet implemented.

## 11. Cost and Operational Considerations

Cost per completed agent task has not yet been measured in currency.

Future operational evaluations should account for:

- Model usage and provider charges.
- Hosting costs.
- External tool charges.
- Retries and failed requests.
- Resource consumption under concurrent usage.

The hosted prototype uses free-tier infrastructure and may experience service cold starts.

## 12. Current Capabilities and Roadmap

### Implemented

- Web-based study workspace.
- Source-based explanations.
- MCP tool integration.
- Guided practice and assessment.
- Answer evaluation and guided review.
- Adaptive next-activity recommendations.
- Active recall.
- Research resource discovery.
- Device-local learning history.
- Hosted prototype deployment.
- Scripted agent capability evaluation.

### Planned

- Enhanced conversational memory.
- Expanded research and web discovery.
- Secure multi-user accounts.
- Cross-device synchronisation.
- Broader agent evaluation and capacity testing.
- Independent learner validation.
- Multilingual learning support.
- Low-bandwidth and offline learning capabilities.

## 13. Known Limitations

- Evaluation coverage is limited to predefined scenarios.
- Generated explanations may contain inaccuracies.
- Source extraction and retrieval may be incomplete.
- Active recall comparison does not establish mastery.
- Browser-local learning data may be lost when browser storage is cleared.
- Hosted response times may vary.
- Production scalability and security have not been fully validated.
- Educational outcomes and commercial demand remain unvalidated.

## 14. Responsible AI Commitment

BAKULI AI STUDY STUDIO follows an iterative approach to responsible AI development, prioritising:

- Controlled agent autonomy.
- Human oversight.
- Transparency of agent capabilities and limitations.
- Source-based learning.
- Privacy-conscious development.
- Evidence-based evaluation.
- Secure development practices.
- Continuous improvement.

## 15. Supporting Documentation

- [Architecture baseline](ARCHITECTURE_BASELINE.md)
- [Governance and evaluation](GOVERNANCE_EVALUATION.md)
- [Product roadmap](ROADMAP.md)
- [Agent reliability report](evaluation/AGENT_RELIABILITY_REPORT.md)
- [Local functional test evidence](evaluation/LOCAL_TEST_EVIDENCE.md)
- [Hosted reliability results](evaluation/LIVE_RELIABILITY_RESULTS.json)
- [Local reliability results](evaluation/LOCAL_RELIABILITY_RESULTS.json)

---

BAKULI AI STUDY STUDIO | Developed by Mary Njuguna

</details>
