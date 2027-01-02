from tests.offline_case import OfflineCase
import os
import unittest
from unittest.mock import AsyncMock, patch

import httpx
from bakuli.agent import ToolCallError
from bakuli.app import app


class AgentToolTests(OfflineCase):
    async def asyncSetUp(self):
        self.env = patch.dict(os.environ, {"OPENAI_API_KEY": ""})
        self.env.start()
        self.client = httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test")
        self.material = (await self.client.post("/api/sample")).json()["material_id"]

    async def asyncTearDown(self):
        await self.client.aclose()
        self.env.stop()

    async def lesson(self, goal):
        response = await self.client.post("/api/learn", json={
            "material_id": self.material, "question": "How does retrieval work?", "goal": goal})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    async def test_no_inference_transport(self):
        with patch("httpx.AsyncHTTPTransport.handle_async_request", side_effect=AssertionError) as send:
            for goal in ("explain", "practice", "plan"):
                result = await self.lesson(goal)
                self.assertTrue(all(e["transport"] == "stdio" for e in result["events"]))
                self.assertTrue(result["sections"][0]["quote"])
                self.assertFalse(result["sections"][0]["text"])
            start = await self.client.post("/api/recall/start", json={
                "material_id": self.material, "question": "How does retrieval work?"})
            answer = await self.client.post("/api/recall/answer", json={
                "recall_id": start.json()["recall_id"], "answer": "A retriever finds relevant passages."})
            self.assertEqual(answer.json()["verdict"], "Self-review")
            self.assertIn("Ungraded", answer.json()["feedback"])
            send.assert_not_called()

    async def test_explanation_stops_after_retrieval(self):
        result = await self.lesson("explain")
        self.assertIsNone(result["quiz"])
        self.assertEqual([e["tool"] for e in result["events"]], ["retrieve_passages"])
        self.assertTrue(result["decisions"])

    async def test_plan_uses_recommendation(self):
        result = await self.lesson("plan")
        self.assertIsNone(result["quiz"])
        self.assertTrue(result["next_activity"])
        self.assertEqual([e["tool"] for e in result["events"]],
                         ["retrieve_passages", "recommend_activity"])

    async def test_practice_and_review_use_tools(self):
        result = await self.lesson("practice")
        self.assertEqual([e["tool"] for e in result["events"]],
                         ["retrieve_passages", "generate_assessment"])
        from bakuli.app import sessions
        correct = sessions[result["lesson_id"]]["quiz"]["correct"]
        response = await self.client.post("/api/answer", json={
            "lesson_id": result["lesson_id"], "answer": (correct + 1) % 3})
        self.assertEqual(response.status_code, 200, response.text)
        answer = response.json()
        self.assertFalse(answer["correct"])
        self.assertEqual([e["tool"] for e in answer["events"]][-2:],
                         ["retrieve_passages", "recommend_activity"])
        self.assertTrue(all(e["duration_ms"] >= 0 for e in answer["events"]))

    async def test_plan_uses_prior_progress(self):
        response = await self.client.post("/api/learn", json={
            "material_id": self.material, "question": "How does retrieval work?",
            "goal": "plan", "prior_attempts": 4, "prior_correct": 1})
        self.assertEqual(response.status_code, 200, response.text)
        result = response.json()
        self.assertIn("Review", result["next_activity"])
        self.assertIn("1 of 4", result["recommendation_reason"])

    async def test_tool_failure_is_reported(self):
        with patch("bakuli.agent.call_learning_tool", new=AsyncMock(
                side_effect=ToolCallError("The retrieve_passages tool is unavailable. Please try again."))):
            response = await self.client.post("/api/learn", json={
                "material_id": self.material, "question": "How does retrieval work?"})
        self.assertEqual(response.status_code, 502)
        self.assertIn("retrieve_passages", response.json()["detail"])
