import unittest

from bakuli.agent import evaluate, explain
from bakuli.materials import passages_from_text


class ReadabilityTests(unittest.TestCase):
    def test_passages_keep_whole_sentences(self):
        sentences = [f"Learning example number {i} describes a complete concept." for i in range(80)]
        passages = passages_from_text(" ".join(sentences), "notes.txt")
        self.assertGreater(len(passages), 1)
        self.assertEqual(" ".join(p["text"] for p in passages), " ".join(sentences))
        for passage in passages:
            self.assertTrue(passage["text"].startswith("Learning example"))
            self.assertTrue(passage["text"].endswith("complete concept."))

    def test_explanation_keeps_complete_sentences(self):
        text = "Retrieval finds relevant passages. A model uses those passages. Sources provide evidence."
        result = explain({"question": "How does retrieval find passages?", "trace": [],
                          "sources": passages_from_text(text, "notes.txt")})
        self.assertTrue(result["sections"])
        self.assertTrue(result["sections"][0]["quote"].startswith("Retrieval finds relevant passages."))
        for section in result["sections"]:
            self.assertIn(section["quote"], text)
            self.assertTrue(section["quote"].endswith("."))
            self.assertIn(section["quote"], result["explanation"])

    def test_feedback_states(self):
        state = {"quiz": {"correct": 1, "options": ["one", "two", "three"]}, "trace": []}
        self.assertTrue(evaluate({**state, "answer": 1})["correct"])
        wrong = evaluate({**state, "answer": 0})
        self.assertFalse(wrong["correct"])
        self.assertIn("Try again", wrong["feedback"])

    def test_concept_questions_use_full_answers(self):
        state = {"question": "How does retrieval work?", "trace": [],
                 "sources": passages_from_text(
                     "A retriever finds relevant passages. A model uses those passages to answer questions.",
                     "notes.txt")}
        from bakuli.agent import local_quiz, adapt
        result = local_quiz(state)
        quiz = result["quiz"]
        self.assertNotIn("____", quiz["prompt"])
        self.assertTrue(all(option.endswith(".") for option in quiz["options"]))
        retry = adapt({**state, **result, "correct": False})
        self.assertIn("Hint", retry["quiz"]["prompt"])
        next_question = adapt({**state, **result, "correct": True})
        self.assertEqual(next_question["quiz"], result["followup_quiz"])
