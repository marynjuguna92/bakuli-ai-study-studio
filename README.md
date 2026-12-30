# Bakuli AI Study Studio

Bakuli AI Study Studio is a learner-focused, agentic AI learning platform. This starter pack is the working source of truth for the project. It separates confirmed decisions from proposals and open questions so that implementation stays grounded.

## Working names
- **Product:** Bakuli AI Study Studio
- **Agent:** Mariposa (working name; check naming/trademark availability before public launch)
- **Championship:** AI Agent Championship
- **Initial external audience:** learners

## Start here
1. Read `PROJECT_INSTRUCTIONS.md` and add its contents to the ChatGPT Project instructions.
2. Read `docs/PROJECT_SUMMARY.md`.
3. Use `docs/CHAMPIONSHIP_MVP.md` to protect the eight-day MVP from scope creep.
4. Keep `docs/DECISION_LOG.md` updated whenever a decision changes.
5. Use the skill guides in `skills/` as working modes, not as claims that the software already implements those capabilities.

## Project folder structure
- `docs/` product, architecture, delivery, governance and decision documents
- `skills/` reusable project-specific working guides for the AI assistant and development process

## Status
Project setup baseline created 27 December 2026. Build start planned for 28 December 2026. The participant guide lists 4 January 2027 as the submission deadline. Our target is 1 January 2027. See [championship requirements](docs/CHAMPIONSHIP_REQUIREMENTS.md) and the [submission preparation pack](docs/submission_2027/SUBMISSION_PLAN.md).

## Run the local prototype

Use Python 3.14 and install Tesseract if you want to read images. On macOS, Tesseract can be installed with Homebrew.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn bakuli.app:app --reload
```

Open http://127.0.0.1:8000 and select **Try sample material**. Ask “How does retrieval work?” to walk through the learning cycle.

The default mode uses source excerpts and a source-based concept quiz without a model account. To generate explanations and concept questions with OpenAI, set `OPENAI_API_KEY` in your environment before starting the app. This sends the question and retrieved passages to OpenAI. `AURA_MODEL` can select the model. Keep the key out of project files.

Run the checks with `python -m unittest discover -s tests -v`.

### Current limits

This is a local, single-process prototype. Workflow sessions are stored in SQLite and expire after 24 hours. The browser stores library materials and progress on that device. TXT and text-based PDF uploads are supported. Scanned PDFs can be uploaded as individual PNG/JPEG pages, which require Tesseract. URL ingestion reads accessible HTML or plain-text pages. The model integration is optional and currently supports OpenAI. Deployment and persistent learner accounts remain future work.

## Mariposa's tool workflows

The web app uses a LangGraph workflow and an MCP client. The Bakuli AI Study Studio MCP server exposes
`retrieve_passages`, `generate_assessment` and `recommend_activity`. The learner's
goal selects an explanation, practice or study-plan path. An incorrect answer
triggers another retrieval before a recommendation and a guided retry. The
Mariposa activity panel shows completed calls, their purpose, transport, result
summary and elapsed time.

The default connection launches the MCP server over stdio. To demonstrate a
separate local MCP service, run this in one terminal

```bash
python -m bakuli.tools --http --port 8001
```

Then start the web app in another terminal

```bash
AURA_MCP_URL=http://127.0.0.1:8001/mcp python -m uvicorn bakuli.app:app --port 8000
```

Use the sample material to compare the three learning goals. The activity panel
shows which tools ran. Submit an incorrect practice answer to see the review
path.

### Prototype boundaries

The planner uses explicit goal and answer rules. Model-generated explanations
and questions are optional. The current demo uses in-memory sessions and a
single app process. Durable storage, multi-user operation, deployment
operations and load testing remain future work. The local HTTP MCP service is
intended for the demonstration.

See [agent architecture and evaluation](docs/AGENT_WORKFLOWS.md) for the
workflow and verification evidence.

## Local memory and operations

The library and progress views use browser IndexedDB. Clearing browser data
removes those local records. The app stores workflow sessions in
`data/mimi.sqlite3` by default. Set `AURA_DATA_PATH` to change that path.
Sessions expire after 24 hours and are cleaned up during subsequent storage
access. Removing a library item removes the browser copy; existing workflow
sessions can remain on the server until expiry.

The app exposes `/api/health` for process liveness and `/api/performance` for
process-local route timing and error counts. Run
`python -m scripts.measure_workflow` for a small local concurrency measurement.
Set `AURA_MCP_URL` if measuring the separate HTTP MCP service.

Bakuli AI Study Studio is the user-selected product name. Formal trademark clearance has not been verified. See
[brand review](docs/BRAND_REVIEW.md) and [delivery status](docs/DELIVERY_STATUS.md).

### In-studio reading

Adding or reopening a source opens the reading desk alongside the learning
session on wider screens. PDFs and images uploaded after this feature was
added are saved as original files in the browser library. Use **Read extracted
text** if the embedded PDF viewer is unavailable. Web pages, samples and older
library entries use the saved text view. The original file is stored only in
the browser library.

### Document notes and revision

Open a document in the studio and select **Notes** to create, edit or remove
notes for that document. Drafts are saved as you type. The library shows each
document’s note count and provides an **Open notes** shortcut. Select
**Revise with Mariposa** to use the saved notes as the study source for a
practice session. **Return to document** restores the original source.

Notes and drafts are stored in this browser’s IndexedDB and are removed when
their document is removed from the library. They do not sync across devices.

### Returning to study

The studio offers **Continue studying** for the last opened material. It restores
the learner's question and learning goal from that browser and shows the
material's note count and latest study date. Draft questions are kept separately
for each document. Removing a library item also removes its saved draft.

This is device-local learning memory. It does not provide accounts, sign-in,
cross-device synchronization or recovery after browser data is cleared.

### Discover study resources

In **Study studio**, choose **Discover** and enter a topic. Mariposa calls the
`search_study_resources` MCP tool and ranks results by topic matches. Review
the source and reason for each result, then choose **Save summary** or
**Save page text**. Saved entries retain the original link in the library.
Page import works for supported text web pages. A search summary is not the
full paper or course.

By default, discovery searches arXiv for scholarly preprints. Set
`BRAVE_SEARCH_API_KEY` in the MCP server environment to use Brave web search
for broader results. The key is optional and should be kept out of project
files. Restart the MCP service after changing its environment or tools.

When live search is unavailable, the studio labels matching results from a
small curated catalog. Topics without a catalog match may return no results.
Search ranking uses term overlap and does not establish peer review or
accuracy. Learners should review sources before saving.

### Active recall

Choose **Active recall** under Learning goal and ask a question about the
current source. Write an explanation from memory, then compare it with
source ideas. Learners can record their own assessment in My progress.
Word overlap provides a comparison cue, not a reliable grade of understanding.
Recall reflections stay in the browser library history.
