import unittest

from bakuli.tools import recommend_activity


class PlanningTests(unittest.TestCase):
    def test_next_activity(self):
        for attempts, correct, reflection, expected in [
            (0, 0, "", "practice"),
            (3, 1, "", "practice"),
            (3, 3, "", "recall"),
            (3, 3, "Needs more practice", "practice"),
            (0, 0, "Could explain it", "practice"),
        ]:
            with self.subTest(attempts=attempts, correct=correct, reflection=reflection):
                plan = recommend_activity("How does retrieval work?", None,
                                          [{"id": "Source 1"}], attempts, correct, reflection)
                self.assertEqual(plan["goal"], expected)
                self.assertEqual(len(plan["steps"]), 3)
                self.assertTrue(plan["reason"])


class PlanningMatrix(unittest.IsolatedAsyncioTestCase):
    def test_decisions(self):
        import json
        from pathlib import Path
        cases = json.loads(Path(__file__).with_name("fixtures").joinpath("planning.json").read_text())
        for name, total, right, reflection, expected, prefix in cases:
            with self.subTest(name=name):
                sources = [] if name == "no evidence" else [{"id": "S1", "text": "Insulation traps air."}]
                args = ("Explain insulation", None, sources, total, right, reflection)
                if expected == "reject":
                    with self.assertRaises(ValueError):
                        recommend_activity(*args)
                    continue
                result = recommend_activity(*args)
                self.assertEqual(result["goal"], expected)
                self.assertTrue(result["activity"].startswith(prefix))
                self.assertEqual(len(result["steps"]), 3)
                self.assertTrue(result["reason"].strip())

    async def test_bad_tool_output(self):
        from unittest.mock import patch
        from bakuli.agent import recommend, ToolCallError
        state = dict(question="Explain insulation", sources=[{"id": "S1", "text": "Insulation traps air."}])
        good = recommend_activity(state["question"], None, state["sources"])
        cases = [[], [None], [good, good]] + [
            [{k: v for k, v in good.items() if k != field}] for field in ("reason","activity","steps","goal")
        ] + [[dict(good, **change)] for change in [
            dict(steps=None), dict(steps=["one"]), dict(steps=["one","two",3]),
            dict(goal="delete"), dict(reason=" "), dict(activity=3)]]
        for values in cases:
            with self.subTest(values=values), patch("bakuli.agent.call_learning_tool", return_value=(values, {})):
                with self.assertRaises(ToolCallError):
                    await recommend(state)
