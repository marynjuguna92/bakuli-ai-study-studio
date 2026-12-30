"""Local Bakuli AI Study Studio learning prototype."""
import uuid
from time import perf_counter
from pathlib import Path
from typing import Literal

import httpx
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from bakuli.agent import ToolCallError, learning_graph, call_learning_tool
from bakuli.materials import MAX_BYTES, passages_from_text, read_file, read_url
from bakuli.storage import SessionStore
from bakuli.observability import record, snapshot
from bakuli.recall import recall_ideas, compare_recall

app = FastAPI(title="Bakuli AI Study Studio")
STATIC = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=STATIC), name="static")
sessions = SessionStore()


@app.middleware("http")
async def measure_request(request, call_next):
    started = perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        route = request.scope.get("route")
        path = getattr(route, "path", "unmatched")
        record(request.method + " " + path, status, (perf_counter() - started) * 1000)


@app.get("/api/health")
def health():
    return {"status": "ok", "scope": "app process"}


@app.get("/api/performance")
def performance():
    return {"scope": "current app process", "routes": snapshot()}


SAMPLE = """Retrieval augmented generation combines information retrieval with text generation.
A retriever finds relevant passages in a knowledge collection. The language model uses those passages
as context when generating an answer. Retrieval can make answers more grounded, but it does not
guarantee that every answer is correct. Source citations help learners check the evidence."""


class RestoreInput(BaseModel):
    title: str = Field(min_length=1, max_length=2000)
    text: str = Field(min_length=1, max_length=200_000)


class URLInput(BaseModel):
    url: str = Field(min_length=8, max_length=2000)


class DiscoveryInput(BaseModel):
    topic: str = Field(min_length=3, max_length=300)


@app.post("/api/discover")
async def discover(body: DiscoveryInput):
    try:
        results, _ = await call_learning_tool(
            "search_study_resources", {"topic": body.topic}, "Find relevant study resources")
    except ToolCallError as exc:
        raise HTTPException(502, "Resource search is unavailable. Please try again later.") from exc
    return results[0]


class LearnInput(BaseModel):
    material_id: str
    goal: Literal["practice", "explain", "plan"] = "practice"
    prior_attempts: int = Field(default=0, ge=0, le=10000)
    prior_correct: int = Field(default=0, ge=0, le=10000)
    question: str = Field(min_length=3, max_length=1000)


class AnswerInput(BaseModel):
    lesson_id: str
    answer: int = Field(ge=0, le=2)


class RecallStartInput(BaseModel):
    material_id: str
    question: str = Field(min_length=3, max_length=1000)


class RecallAnswerInput(BaseModel):
    recall_id: str
    answer: str = Field(min_length=10, max_length=12000)


@app.post("/api/recall/start")
async def start_recall(body: RecallStartInput):
    material = sessions.get(body.material_id)
    if not material or "passages" not in material:
        raise HTTPException(404, "Add a study material first.")
    try:
        sources, _ = await call_learning_tool("retrieve_passages", {
            "question": body.question, "passages": material["passages"]}, "Find evidence for active recall")
    except ToolCallError as exc:
        raise HTTPException(502, "Recall could not start. Please try again.") from exc
    ideas = recall_ideas(sources, body.question)
    if not ideas:
        raise HTTPException(400, "No suitable passage was found. Try a question using words from your material.")
    ident = str(uuid.uuid4())
    sessions[ident] = {"kind": "recall", "ideas": ideas, "question": body.question}
    return {"recall_id": ident, "prompt": body.question}


@app.post("/api/recall/answer")
def answer_recall(body: RecallAnswerInput):
    state = sessions.get(body.recall_id)
    if not state or state.get("kind") != "recall":
        raise HTTPException(404, "Start a recall session first.")
    if len(body.answer.strip()) < 10:
        raise HTTPException(400, "Write a little more of your explanation first.")
    return compare_recall(body.answer, state["ideas"])


def save_material(text: str, title: str) -> dict:
    passages = passages_from_text(text, title)
    ident = str(uuid.uuid4())
    sessions[ident] = {"passages": passages, "title": title}
    return {"material_id": ident, "title": title, "characters": len(text), "text": text}


@app.get("/")
def home():
    return FileResponse(STATIC / "index.html")


@app.post("/api/sample")
def sample():
    return save_material(SAMPLE, "Introduction to retrieval")


@app.post("/api/materials/restore")
def restore_material(body: RestoreInput):
    try:
        return save_material(body.text, body.title)
    except ValueError as exc:
        raise HTTPException(400, str(exc)) from exc


@app.post("/api/materials/file")
async def upload(file: UploadFile = File(...)):
    try:
        data = await file.read(MAX_BYTES + 1)
        title = Path(file.filename or "Study material").name
        return save_material(read_file(data, title), title)
    except (ValueError, UnicodeError) as exc:
        raise HTTPException(400, str(exc)) from exc
    finally:
        await file.close()


@app.post("/api/materials/url")
async def add_url(body: URLInput):
    try:
        return save_material(await read_url(body.url), body.url)
    except (ValueError, httpx.HTTPError) as exc:
        raise HTTPException(400, "Could not read the page. Use an accessible text or HTML page.") from exc


@app.post("/api/learn")
async def learn(body: LearnInput):
    material = sessions.get(body.material_id)
    if not material or "passages" not in material:
        raise HTTPException(404, "Add a study material first.")
    if body.prior_correct > body.prior_attempts:
        raise HTTPException(400, "Correct answers cannot exceed attempts.")
    try:
        state = await learning_graph.ainvoke({
            "mode": "learn", "goal": body.goal, "question": body.question, "passages": material["passages"],
            "prior_attempts": body.prior_attempts, "prior_correct": body.prior_correct,
        })
    except ToolCallError as exc:
        raise HTTPException(502, str(exc)) from exc
    except (ValueError, httpx.HTTPError) as exc:
        raise HTTPException(400, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(502, "The learning workflow could not finish. Please try again.") from exc
    lesson_id = str(uuid.uuid4())
    sessions[lesson_id] = state
    quiz = state.get("quiz")
    return {"lesson_id": lesson_id, "explanation": state["explanation"],
            "sections": state["sections"], "sources": state["sources"], "trace": state["trace"],
            "events": state.get("events", []), "decisions": state.get("decisions", []),
            "next_activity": state.get("next_activity"),
            "recommendation_reason": state.get("recommendation_reason"),
            "quiz": {"prompt": quiz["prompt"], "options": quiz["options"]} if quiz else None}


@app.post("/api/answer")
async def answer(body: AnswerInput):
    state = sessions.get(body.lesson_id)
    if not state or "quiz" not in state:
        raise HTTPException(404, "Start a learning session first.")
    try:
        result = await learning_graph.ainvoke({**state, "mode": "assess", "answer": body.answer})
    except ValueError as exc:
        raise HTTPException(502, str(exc)) from exc
    except Exception as exc:
        raise HTTPException(502, "The learning workflow could not finish. Please try again.") from exc
    sessions[body.lesson_id] = result
    follow_up = None
    if state.get("round", 1) == 1:
        quiz = result["quiz"]
        follow_up = {"prompt": quiz["prompt"], "options": quiz["options"]}
    return {"correct": result["correct"], "feedback": result["feedback"], "next_activity": result["next_activity"],
            "follow_up": follow_up, "trace": result["trace"], "events": result.get("events", []),
            "decisions": result.get("decisions", [])}
