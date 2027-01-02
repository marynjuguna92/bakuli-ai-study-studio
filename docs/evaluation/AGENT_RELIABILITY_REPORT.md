# Mariposa | Workflow reliability

The candidate completed ten scripted scenarios through local ASGI and real
stdio MCP. The runner uses synthetic inputs, temporary sessions and no paid
model. Run `python -B -m scripts.evaluate_reliability` from the project root.
BAKULI_TEST_URL cannot direct this runner to a hosted deployment.

The 29 December 2026 hosted run measured an earlier build. Its recorded mean
of 16.13 seconds includes network and workflow overhead. It cannot predict
current latency. The new recall scenario explicitly checks ungraded self-review
and evidence. The earlier and current runs do not provide twenty unique cases.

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

[Methods](../PHASE2_EVALUATION.md) · [Security](../PILOT_SECURITY.md)

<details><summary>Historical public version only. Earlier claims and instructions are superseded above.</summary>

# Mariposa | Agent Reliability Evaluation Report

**Product:** BAKULI AI STUDY STUDIO  
**Agent:** Mariposa  
**Developer:** Mary Njuguna  
**Evaluation date:** 29 December 2026  
**Live application:** https://bakuli.onrender.com

## 1. Evaluation Objective

The objective of this evaluation is to assess Mariposa's ability to successfully execute predefined learning workflows, invoke appropriate tools, respond to learner inputs and produce expected outcomes within its defined operational boundaries.

## 2. Primary Performance Metric

**Agent Task Execution Success Rate (ATESR)**

ATESR = (Successfully Completed Tasks / Total Attempted Tasks) × 100

A task is considered successful only when all its predefined acceptance checks pass.

## 3. Evaluation Summary

| Metric | Hosted environment | Local environment |
|---|---:|---:|
| Total scenarios | 10 | 10 |
| Passed | 10 | 10 |
| Failed | 0 | 0 |
| Observed task execution success rate | 100% | 100% |

The hosted and local evaluations used the same ten predefined scenarios. They represent two environment-specific runs rather than twenty independent scenarios.

## 4. Evaluation Methodology

Ten predefined end-to-end scenarios were executed using synthetic study excerpts.

The evaluation script called the application's normal API endpoints sequentially and assessed the resulting responses against scenario-specific acceptance criteria.

The acceptance checks covered:

- Successful request completion.
- Source evidence retrieval.
- Explanation generation.
- Appropriate retrieval tool invocation.
- Assessment generation and tool invocation.
- Answer evaluation and expected feedback.
- Additional evidence retrieval following an incorrect answer.
- Next-activity recommendations.
- Active recall comparison.
- Handling of an unrelated question without an unsupported answer.

### Evaluation Environments

**Hosted environment**

The deployed BAKULI AI STUDY STUDIO prototype hosted on Render.

**Local environment**

The local application using real stdio MCP integration and deterministic source-based processing.

The hosted model configuration was not independently established during this evaluation.

## 5. Detailed Evaluation Results

| ID | Test scenario | Local result | Hosted result | Hosted elapsed time |
|---|---|---|---|---:|
| 01 | Explain retrieval | Pass | Pass | 10.24 s |
| 02 | Explain spaced practice | Pass | Pass | 8.71 s |
| 03 | Explain osmosis | Pass | Pass | 8.57 s |
| 04 | Plan revision | Pass | Pass | 18.16 s |
| 05 | Practice with a correct answer | Pass | Pass | 26.31 s |
| 06 | Practice with an incorrect answer | Pass | Pass | 32.98 s |
| 07 | Practice osmosis | Pass | Pass | 23.14 s |
| 08 | Handle an unrelated question | Pass | Pass | 8.21 s |
| 09 | Active recall | Pass | Pass | 9.29 s |
| 10 | Plan using prior progress | Pass | Pass | 15.72 s |

**Final result: All ten predefined scenarios passed in both evaluation environments.**

## 6. Hosted Execution Time

| Metric | Recorded value |
|---|---:|
| Mean elapsed task time | 16.13 seconds |
| Minimum elapsed task time | 8.21 seconds |
| Maximum elapsed task time | 32.98 seconds |

Elapsed task time includes material creation, applicable answer requests, network communication and possible hosting service warm-up.

These measurements represent end-to-end workflow execution times from one scripted run and should not be interpreted as a controlled latency benchmark.

## 7. Demonstrated Agent Capabilities

### Source-Based Learning

The tested workflows successfully retrieved relevant source passages and returned explanations connected to selected study material.

### Tool Integration

The evaluation confirmed expected retrieval, assessment and recommendation tool usage in applicable scenarios.

### Adaptive Learning Workflow

When a learner submitted an incorrect answer, the tested workflow retrieved additional evidence and provided a recommended next activity.

### Learning Activity Recommendations

The agent successfully returned next-activity recommendations, including in a scenario where prior learning progress was provided.

### Active Recall

The active recall scenario successfully initiated a recall activity and returned a comparison response.

### Operational Boundaries

The unrelated-question scenario passed its acceptance check for avoiding an unsupported answer.

This demonstrates the expected boundary behaviour for the tested scenario, not universal protection against unsupported responses.

## 8. Supporting Functional Tests

Additional automated functional testing was recorded on 28 December 2026.

| Test suite | Passed | Failed |
|---|---:|---:|
| Python functional tests | 28 | 0 |
| Browser-memory tests | 3 | 0 |
| Total | 31 | 0 |

These functional tests are reported separately from the agent task execution success rate.

Further details are available in [Local Functional Test Evidence](LOCAL_TEST_EVIDENCE.md).

## 9. Evaluation Limitations

The observed 100% task execution success rate applies only to the ten predefined scenarios and their specified acceptance checks.

This evaluation does not establish:

- Universal factual accuracy.
- Semantic correctness of every generated explanation.
- Educational effectiveness or improved learning outcomes.
- Reliability across all possible learner requests.
- Production uptime or scalability.
- Performance under concurrent usage.
- Independent learner satisfaction.
- Commercial demand.

The evaluation used synthetic study excerpts covering a limited number of topics.

Source presence and explanation presence checks do not independently establish the semantic accuracy of generated content.

Cost per completed task has not yet been measured in currency.

## 10. Evaluation Evidence

The recorded machine-readable results are available below:

- [Hosted reliability results](LIVE_RELIABILITY_RESULTS.json)
- [Local reliability results](LOCAL_RELIABILITY_RESULTS.json)
- [Local functional test evidence](LOCAL_TEST_EVIDENCE.md)

The original evaluation was executed using the project's internal `scripts.evaluate_reliability` module.

The evaluation script is not currently distributed in this public repository. The published results document the recorded execution outcomes and acceptance checks but do not yet provide a fully reproducible public evaluation suite.

## 11. Conclusion

On 29 December 2026, Mariposa achieved a 100% observed Agent Task Execution Success Rate across ten predefined workflow scenarios in both local and hosted environments.

The evaluation demonstrates successful execution of the tested source-based learning workflows, including retrieval, assessment, answer evaluation, guided review, recommendations and active recall.

These results establish an initial functional reliability baseline for continued development and future evaluation.

---

BAKULI AI STUDY STUDIO | Developed by Mary Njuguna

</details>
