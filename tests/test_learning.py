from tests.offline_case import OfflineCase
import asyncio
import os
import shutil
import unittest
from io import BytesIO
from unittest.mock import patch

import httpx
from PIL import Image, ImageDraw, ImageFont

from bakuli.app import app
from bakuli.materials import passages_from_text, read_file, read_url


class MaterialTests(OfflineCase):
    def test_text_file(self):
        text = read_file(b"Learning uses examples.", "notes.txt")
        self.assertEqual(passages_from_text(text, "notes.txt")[0]["title"], "notes.txt")

    def test_empty_material(self):
        with self.assertRaises(ValueError):
            passages_from_text("   ", "empty")

    @unittest.skipUnless(shutil.which("tesseract"), "Tesseract is not installed")
    def test_image_text(self):
        image = Image.new("RGB", (900, 160), "white")
        draw = ImageDraw.Draw(image)
        font = ImageFont.load_default(size=48)
        draw.text((20, 30), "Learning requires practice", fill="black", font=font)
        data = BytesIO()
        image.save(data, format="PNG")
        self.assertIn("Learning", read_file(data.getvalue(), "notes.png"))

    async def test_web_page_extraction(self):
        transport = httpx.MockTransport(lambda request: httpx.Response(
            200, text="<html><body><p>Learning requires practice.</p></body></html>",
            headers={"content-type": "text/html"}))
        client = httpx.AsyncClient(transport=transport)
        with patch("bakuli.public_web.resolve_page", return_value=["93.184.216.34"]), patch(
                "bakuli.public_web.httpx.AsyncClient", return_value=client):
            self.assertIn("Learning requires practice", await read_url("https://example.com/lesson"))


class LearningTests(OfflineCase):
    async def test_full_learning_cycle(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}):
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
                material = (await client.post("/api/sample")).json()
                response = await client.post("/api/learn", json={
                    "material_id": material["material_id"], "question": "How does retrieval work?"})
                self.assertEqual(response.status_code, 200, response.text)
                lesson = response.json()
                self.assertTrue(lesson["sources"])
                self.assertIn("MCP:", lesson["trace"][0])
                self.assertNotIn("correct", lesson["quiz"])
                first = (await client.post("/api/answer", json={"lesson_id": lesson["lesson_id"], "answer": 0})).json()
                self.assertIsNotNone(first["follow_up"])
                final = (await client.post("/api/answer", json={"lesson_id": lesson["lesson_id"], "answer": 1})).json()
                self.assertIsNone(final["follow_up"])
                self.assertTrue(final["next_activity"])

    async def test_unrelated_question(self):
        with patch.dict(os.environ, {"OPENAI_API_KEY": ""}):
            async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
                material = (await client.post("/api/sample")).json()
                response = await client.post("/api/learn", json={
                    "material_id": material["material_id"], "question": "What is photosynthesis?"})
                self.assertEqual(response.status_code, 400)
