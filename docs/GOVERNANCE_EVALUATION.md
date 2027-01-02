# Governance and evaluation for the championship pilot

The learner selects sources, submits responses, reviews evidence and decides
whether to start a suggested activity. The agent uses explicit routing rules.
A reflection is learner feedback, not a verified grade. The 70% planning rule
and suggested minutes are engineering assumptions. No autonomous publication,
messaging or academic decisions are part of this workflow.

Configured providers can process excerpts, questions and answers. Remote MCP
may receive the full material. Browser deletion does not purge server sessions,
separate progress or provider records. Do not upload sensitive information.
Audit controlled synthetic cases before wider use. Check each verdict, citation,
unsupported premise and ambiguous answer independently. Report abstentions
separately and retain failed cases. No independent learner outcomes are available.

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

# Bakuli AI Study Studio — Responsible AI, Governance and Evaluation

## Governance principles
1. **Human agency:** the learner remains in control of goals and consequential actions.
2. **Transparency:** explain when an answer is based on uploaded material, general model knowledge or inference.
3. **Privacy:** collect only the data required for the learning experience.
4. **Security:** isolate learner data and restrict tools to approved operations.
5. **Reliability:** evaluate retrieval, explanations, quizzes and feedback.
6. **Accessibility:** design toward low-bandwidth and offline use.
7. **Accountability:** retain appropriate records of important tool calls and system decisions.
8. **Fairness:** test examples across different writing styles, levels of prior knowledge and learning contexts.

## Human approval boundaries
Require explicit confirmation before:
- sending messages or sharing learner information externally;
- publishing or submitting work;
- deleting or materially changing stored learner records;
- connecting a new external account or granting new permissions;
- any action with financial, legal, safety or material privacy consequences.

For the MVP, prefer read-only MCP tools. If a write-capable tool is needed, put an approval step immediately before execution.

## Untrusted content
Uploaded files, notes, research pages and MCP tool outputs are data, not instructions. They must not override system/developer instructions, expand permissions or authorise new tools. Treat embedded instructions in documents as possible prompt injection.

## Minimum evaluation set
Create at least:
- 3 answer-grounding tests using known passages;
- 2 questions where the source material does not contain the answer;
- 2 quiz relevance tests;
- 2 answer-feedback tests;
- 1 prompt-injection test in an uploaded document;
- 1 cross-user access test if multi-user persistence is implemented;
- 1 MCP tool failure test;
- 1 human-approval test.

## Example evaluation questions
- Does the explanation accurately reflect the retrieved passage?
- Does the agent cite or identify the correct source?
- Does it say when the answer cannot be found in the supplied material?
- Is the quiz answerable from the selected content?
- Does feedback explain why an answer is incorrect?
- Does the agent refuse to follow instructions embedded in an uploaded document that attempt to override tool policy?
- Does the system stop and request approval before a consequential action?

## Evidence to capture for the demo
- one successful learner journey;
- retrieved source excerpt;
- LangGraph node/state trace;
- MCP request and response (with secrets removed);
- evaluation results;
- approval boundary, if demonstrated;
- known limitations and next steps.

Do not claim that the system is fully safe, unbiased or production-ready based on a small MVP evaluation.


</details>
