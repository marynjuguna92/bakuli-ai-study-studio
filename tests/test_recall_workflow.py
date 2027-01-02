from tests.offline_case import OfflineCase
import unittest
from unittest.mock import AsyncMock, patch

import httpx

from bakuli.app import app, SAMPLE
from bakuli.materials import passages_from_text
from bakuli.recall import compare_recall, recall_ideas


class RecallTests(OfflineCase):
    async def test_comparison_is_a_guide(self):
        ideas = [{"text": "A retriever finds relevant passages.", "source_id": "Source 1"}]
        result = await compare_recall(ideas[0]["text"], {"ideas": ideas, "question": "What is retrieval?"})
        self.assertEqual(result["verdict"], "Self-review")
        self.assertEqual(result["ideas"], ideas)
        self.assertIn("Ungraded self-review", result["feedback"])
        self.assertIn("Compare your answer", result["feedback"])
        self.assertNotIn("word_match", result["ideas"][0])

    def test_source_ideas_are_ranked(self):
        ideas = recall_ideas([{"id": "Source 1", "text":
            "Other things happen often. A retriever finds relevant passages. "
            "The model uses retrieved passages."}], "How does retrieval work?")
        self.assertIn("retriev", ideas[0]["text"].lower())
        self.assertEqual(ideas[0]["source_id"], "Source 1")

    async def test_recall_hides_ideas_until_answer(self):
        sources = passages_from_text(SAMPLE, "Introduction to retrieval")
        with patch("bakuli.app.call_learning_tool", new=AsyncMock(return_value=(sources, {}))):
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
                material = (await client.post("/api/sample")).json()
                start = await client.post("/api/recall/start", json={
                    "material_id": material["material_id"], "question": "How does retrieval work?"})
                self.assertEqual(start.status_code, 200)
                self.assertNotIn("ideas", start.json())
                answer = await client.post("/api/recall/answer", json={
                    "recall_id": start.json()["recall_id"], "answer": "A retriever finds relevant passages."})
                self.assertEqual(answer.status_code, 200)
                self.assertTrue(answer.json()["ideas"])

    async def test_missing_material_has_clear_error(self):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            response = await client.post("/api/recall/start", json={
                "material_id": "missing", "question": "How does retrieval work?"})
            self.assertEqual(response.status_code, 404)
            self.assertIn("study material", response.json()["detail"])
