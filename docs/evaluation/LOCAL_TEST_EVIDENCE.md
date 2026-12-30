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