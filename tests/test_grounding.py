import json
import unittest
from pathlib import Path
from unittest.mock import patch

import httpx

from bakuli.agent import explain, model_explain
from bakuli.grounding import verified_sources
from bakuli.tools import retrieve_passages

CASES = json.loads((Path(__file__).parent / "fixtures/grounding.json").read_text())


class Grounding(unittest.IsolatedAsyncioTestCase):
    def test_retrieval(self):
        for question, text, expected in CASES["retrieval"]:
            with self.subTest(question=question, text=text):
                source = {"id": "S1", "text": text}
                self.assertEqual(bool(retrieve_passages(question, [source])), expected)
                self.assertEqual(bool(verified_sources(question, [source], [source])), expected)

    def test_tool_provenance(self):
        source = dict(id="S1", text="Insulation traps air.", title="Original")
        results = [dict(source, id="S2"), dict(source, text="Insulation traps water.")]
        self.assertEqual(verified_sources("Explain insulation", [source], results), [])
        self.assertEqual(verified_sources("Explain insulation", [source], [dict(source, title="Fake")]), [source])

    @patch.dict("os.environ", OPENAI_API_KEY="mock")
    async def test_sections(self):
        source = dict(id="S1", text="Heat causes expansion. Heat increases pressure by 20%.")
        state = dict(question="Explain heat", sources=[source], trace=[])
        with patch("httpx.AsyncClient.post") as post:
            for name, quote, claim, sid, expected in CASES["sections"]:
                with self.subTest(name=name):
                    section = dict(title="Heat", quote=quote, text=claim, source_id=sid)
                    content = json.dumps(dict(sections=[section]))
                    post.return_value = httpx.Response(200, request=httpx.Request("POST", "https://example.org"),
                        json={"choices": [{"message": {"content": content}}]})
                    result = await model_explain(state)
                    self.assertEqual(result["sections"], [section] if expected else explain(state)["sections"])
                    self.assertIn(result["sections"][0]["quote"], source["text"])
            self.assertEqual(post.await_count, len(CASES["sections"]))
