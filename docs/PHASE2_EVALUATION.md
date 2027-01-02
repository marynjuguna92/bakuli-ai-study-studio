# Mariposa local evaluation

**Championship configuration** — LangGraph coordinates local stdio MCP tools.
Mariposa selects cited source excerpts, builds rule-based quizzes and recommends
the next activity. Recall is ungraded self-review. OpenAI, Ollama, remote MCP
and paid search are off. No model downloads or startup are needed. Live semantic
evaluation is deferred until after submission. Web page import is disabled.
Learners can search arXiv, open external links and save summaries. Search sends
the topic to arXiv and may fall back to curated resources.

## Championship verification

The zero-cost suite contains 68 Python tests on each runtime, including 27 pilot
security and privacy checks. It adds three security tests for disabled imports,
explicit opt-in and proxy header handling, plus a no-inference transport check.
The browser suite adds summary-only discovery controls for 14 checks in all.
The new discovery UI check uses a simulated result. Other local checks retain
the same denominators as the baseline below. The deployment still needs a
hosted smoke test. Do not run a model evaluation for this release.


Run from the project root in an environment with requirements.txt installed.
The OCR check requires Tesseract. The browser script needs Node.js, a resolvable
Playwright package and Chrome. These are test tools only. Use an empty output
directory for each new run and keep raw logs private because they include paths.

```sh
python -B -m unittest discover -s tests -v
node --test tests/workspace-memory.test.cjs
python -B -m scripts.evaluate_reliability
python -B -m scripts.evaluate_recall
python -B -m scripts.measure_workflow
python -B -m scripts.browser_checks
```

Run each command separately and check its exit status. The workflow and timing
scripts use in-process ASGI with real local stdio MCP subprocesses. The Chrome
runner starts a loopback server on an ephemeral port with a fresh browser context.
These scripts use temporary SQLite stores, disable configured providers and
ignore hosted test targets. The recall evaluator uses synthetic data in memory.
Discovery provider responses in unit tests are simulated. No test requires
hosted credentials.

## Historical Phase 2 local baseline

| Check | Result | Interpretation |
|---|---|---|
| Python 3.13.16 and 3.14.3 | 64/64 each | Same suite repeated. 40 application and 24 pilot protection tests per run |
| Node 24.18.0 | 3/3 | Workspace drafts and restoration |
| Local workflow cases | 10/10 | Scripted completion with synthetic inputs and no grading model |
| Grounding | 6/6 retrieval, 11/11 simulated sections | Expected accept or reject paths |
| Planning matrix | 11/11 | Nine recommendations and two rejections |
| Malformed tool responses | 13/13 | Controlled errors for absent, ambiguous or malformed recommendations |
| Offline recall | 9/9 self-review, 0 graded | No estimate of semantic accuracy |
| Headless Chrome | 13/13 | Includes keyboard access, 390px width and a deliberately delayed response |
| Python 3.13 practice timing | 4/4 completed | One local concurrent batch, median 1381 ms and maximum 1391 ms |

No failures or skips in the final runs. The matrix checks are subtests in
the Python suite. The Python counts include mocks. Do not sum these rows.
The arXiv fixture produced a Beautiful Soup locator warning during parsing.
The mobile check uses a browser viewport. Physical devices, screen readers,
hosted latency, learning gains and live model performance remain unverified.

## Expected behaviour

- tests/fixtures/grounding.json contains question, source and expected retrieval
  decision, followed by named quotation, claim, source ID and acceptance cases.
  The shared heat passage is in tests/test_grounding.py. Reject altered sources,
  fragments, mismatched IDs, obvious embedded directives and selected unsupported
  claims. Fall back to verbatim excerpts from extracted material or ask for a
  better question. Extraction normalises whitespace. English token matching,
  sentence splitting, negation, number and causal checks can reject good
  paraphrases or accept misleading claims. They cannot establish truth.
- tests/fixtures/planning.json records name, attempts, correct count, reflection,
  expected goal and activity prefix. Without a reflection, no attempts lead to
  practice, scores below 70% lead to review and scores at or above 70% lead
  to recall. A request for practice prioritises review. Reported confidence
  triggers a quiz to check it. The 70% threshold and four to six minute
  durations are engineering heuristics. No activity starts without learner
  action. Invalid tool results are exercised in tests/test_planning.py.
- tests/fixtures/recall.json supplies the question, source and nine labelled
  answers. Each row gives name, answer, expected verdict and optional source
  override. Three correct answers cover literal, paraphrased and synonymous
  language. One omits a mechanism. Three contradict or reverse the relationship.
  Two lack evidence for the proposed explanation. These labels are developer
  expectations. Independent educators have not reviewed them.
- tests/test_recall.py simulates evidence IDs and timeout handling.
  tests/test_evaluation.py intentionally simulates an always-correct grader to
  check that only three labels match. That result tests the scorer alone.
  Self-review is ungraded even when the answer is identical to the source.

The older sentence test now checks complete quotations and their inclusion
in the explanation. The asynchronous recall test checks ungraded guidance,
retained evidence and absence of the obsolete word-match score.

## Optional semantic run after submission only

Only on a machine running a trusted, installed, offline Ollama model with
adequate memory, explicitly provide its local name.

```sh
python -B -m scripts.evaluate_recall --local-model "$LOCAL_MODEL"
```

This uses the loopback Ollama endpoint with the hosted key disabled. Use a
local model only. Record its version and digest, graded count, abstentions,
mismatches and evidence. Inspect the feedback manually. The command exits
nonzero for a mismatch or ungraded case. It cannot validate a different
provider or prove reliability on real learner answers.

## Release interpretation

The historical hosted run on 29 December 2026 completed 10/10 scenarios.
The current local run repeats the scenario types with revised fallback checks.
Do not pool the counts. The current runner ignores BAKULI_TEST_URL. The older
hosted and local JSON files remain historical evidence.

The 64 tests on each runtime include 24/24 security and privacy tests. No live
OpenAI grading, explanation or assessment results are available for this release.
Report graded cases out of nine first, then correct verdicts out of graded
cases. With zero grades, accuracy is undefined. Record unavailable responses,
invalid citations and timeouts separately. A human reviewer must check each
generated claim against the source and verify exactly one defensible quiz answer.

For browser reproduction install Node 24 and Chrome, then make Playwright
available to Node. For example, in a disposable test checkout run
`npm install --no-save --package-lock=false playwright` before the browser
command. Do not install browser tooling on the production service. The
application tests use synthetic examples. Chrome viewport checks do not
replace physical device or screen-reader testing.
