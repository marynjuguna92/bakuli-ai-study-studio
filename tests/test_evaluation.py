import json
import unittest
from unittest.mock import patch

import httpx

from bakuli.recall import VERDICTS
from scripts.evaluate_recall import evaluate


class EvaluationTests(unittest.IsolatedAsyncioTestCase):
    @patch.dict("os.environ", OPENAI_API_KEY="mock", BAKULI_RECALL_MODEL="mock")
    async def test_offline_default(self):
        with patch("httpx.AsyncClient.post") as post:
            report = await evaluate()
            post.assert_not_called()
        self.assertEqual(report["ungraded"], 9)
        self.assertEqual(report["graded"], 0)
        self.assertIsNone(report["matches"])

    async def test_simulated_reporting(self):
        # Deliberately issue the same verdict for every answer to test the scorer.
        message = json.dumps(dict(verdict="correct", feedback="Simulated.", evidence=[1]))
        with patch("httpx.AsyncClient.post") as post:
            post.return_value = httpx.Response(200, request=httpx.Request("POST", "http://localhost"),
                                               json={"message": {"content": message}})
            report = await evaluate("fake")
            self.assertEqual(post.await_count, 9)
            for call in post.await_args_list:
                self.assertEqual(call.args[0], "http://127.0.0.1:11434/api/chat")
        self.assertEqual(report["graded"], 9)
        self.assertEqual(report["matches"], 3)
        self.assertEqual({row["expected"] for row in report["results"]}, set(VERDICTS.values()))
