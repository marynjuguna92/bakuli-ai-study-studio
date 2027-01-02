# Local release evidence

Run `python -B -m unittest discover -s tests -v` and
`node --test tests/workspace-memory.test.cjs` from the root. The final Python
runs had zero failures and skips on both versions. The arXiv fixture emitted a
non-fatal parser warning. A first Chrome run used an absent answer selector.
The corrected rerun passed all workflows, including stale response rejection,
note persistence, learner reflection and keyboard access to the privacy notice.
A 390px viewport was used. An earlier four-request local practice batch completed in
1381 ms median and 1391 ms maximum. No hosted load test was performed.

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

# BAKULI AI STUDY STUDIO | Local Functional Test Evidence

**Agent:** Mariposa  
**Developer:** Mary Njuguna  
**Test date:** 28 December 2026  
**Environment:** Local development environment  
**Evaluation type:** Automated functional testing

## 1. Objective

The objective of functional testing is to verify the behaviour of core application components, learning workflows, data processing and browser-based memory functionality.

## 2. Test Results

| Test suite | Passed | Failed | Total |
|---|---:|---:|---:|
| Python functional tests | 28 | 0 | 28 |
| Browser-memory tests | 3 | 0 | 3 |
| Total | 31 | 0 | 31 |

**Observed functional test pass rate: 100%.**

## 3. Functional Test Coverage

The Python test suite covered:

- Learning workflows.
- Handling unrelated questions.
- Text, PDF and image extraction.
- Learning goal routing.
- Practice and guided review.
- Resource discovery fallback.
- Content readability.
- Active recall.
- Session persistence.

The browser-memory test suite evaluated browser-based workspace memory logic.

## 4. Test Execution

The original Python functional tests were executed using:

```bash
python -m unittest discover -s tests -v
```

The browser-memory tests were executed using:

```bash
node --test tests/workspace-memory.test.cjs
```

These commands document the original test execution procedure. The test suite is not currently distributed in this public repository.

## 5. Observed Warnings

The Python test run produced:

- A BeautifulSoup URL-input warning.
- An expected invalid-PDF diagnostic during an invalid-file test.

Neither diagnostic caused a test failure. The URL-input warning remains an item for further investigation.

## 6. Evaluation Limitations

The recorded functional test results do not establish:

- Universal application reliability.
- Educational effectiveness.
- Production capacity or scalability.
- Public service uptime.
- Commercial viability.
- Performance under concurrent usage.

Live resource discovery and optional model assistance remain dependent on the execution environment.

Functional test results are reported separately from the Agent Task Execution Success Rate.

## 7. Related Evaluation Evidence

- [Agent reliability evaluation report](AGENT_RELIABILITY_REPORT.md)
- [Hosted reliability results](LIVE_RELIABILITY_RESULTS.json)
- [Local reliability results](LOCAL_RELIABILITY_RESULTS.json)
- [Mariposa AI Agent Card](../AGENT_CARD.md)

## 8. Conclusion

On 28 December 2026, all 31 recorded automated functional tests passed in the local development environment.

These results provide an initial functional testing baseline supporting the continued development and evaluation of BAKULI AI STUDY STUDIO.

---

BAKULI AI STUDY STUDIO | Developed by Mary Njuguna

</details>
