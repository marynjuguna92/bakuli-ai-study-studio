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
