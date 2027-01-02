import json
import unittest
from unittest.mock import patch

import httpx

from bakuli.recall import compare_recall


class RecallTests(unittest.IsolatedAsyncioTestCase):
    @patch.dict("os.environ", {"OPENAI_API_KEY": "mock", "BAKULI_RECALL_MODEL": ""})
    async def test_citations_and_invalid_evidence(self):
        state = {"question": "How does insulation work?", "ideas": [],
                 "sources": [{"id": "S1", "text": "Insulation traps air. This slows heat transfer."}]}
        with patch("httpx.AsyncClient.post") as post:
            for ids in [[2], [0], [3], [], ["1"]]:
                content = json.dumps({"verdict": "correct", "feedback": "You described reduced heat loss.",
                                      "evidence": ids})
                post.return_value = httpx.Response(200, request=httpx.Request("POST", "https://example.org"),
                    json={"choices": [{"message": {"content": content}}]})
                result = await compare_recall("It stops warmth escaping so quickly.", state)
                if ids == [2]:
                    self.assertEqual(result["ideas"], [{"source_id": "S1", "text": "This slows heat transfer."}])
                    self.assertEqual(result["verdict"], "Correct")
                else:
                    self.assertEqual(result["verdict"], "Self-review")

    @patch.dict("os.environ", {"BAKULI_RECALL_MODEL": "mock"})
    async def test_no_grade_on_timeout(self):
        with patch("httpx.AsyncClient.post", side_effect=httpx.ReadTimeout("timeout")):
            result = await compare_recall("Insulation speeds heat transfer.",
                {"question": "How does insulation work?", "ideas": [{"text": "Insulation slows heat transfer."}]})
            self.assertEqual(result["verdict"], "Self-review")
