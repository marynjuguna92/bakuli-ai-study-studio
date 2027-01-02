from tests.offline_case import OfflineCase
import unittest
from io import BytesIO

import httpx
from pypdf import PdfWriter
from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject

from bakuli.app import app
from bakuli.materials import passages_from_text, read_file


def make_pdf(*texts: str) -> bytes:
    writer = PdfWriter()
    for text in texts:
        page = writer.add_blank_page(width=612, height=792)
        if text:
            font = DictionaryObject({
                NameObject("/Type"): NameObject("/Font"),
                NameObject("/Subtype"): NameObject("/Type1"),
                NameObject("/BaseFont"): NameObject("/Helvetica"),
            })
            page[NameObject("/Resources")] = DictionaryObject({
                NameObject("/Font"): DictionaryObject({NameObject("/F1"): writer._add_object(font)})
            })
            stream = DecodedStreamObject()
            stream.set_data(f"BT /F1 12 Tf 50 700 Td ({text}) Tj ET".encode())
            page[NameObject("/Contents")] = writer._add_object(stream)
    output = BytesIO()
    writer.write(output)
    return output.getvalue()


class PDFTests(OfflineCase):
    def test_extract_pages(self):
        text = read_file(make_pdf("Plants use sunlight.", "Roots absorb water."), "biology.pdf")
        passages = passages_from_text(text, "biology.pdf")
        self.assertEqual([p["page"] for p in passages], ["1", "2"])
        self.assertIn("Roots absorb water", passages[1]["text"])

    def test_scanned_or_invalid_pdf(self):
        with self.assertRaisesRegex(ValueError, "no selectable text"):
            read_file(make_pdf(""), "scan.pdf")
        with self.assertRaisesRegex(ValueError, "could not be read"):
            read_file(b"not a pdf", "broken.pdf")

    async def test_pdf_upload_and_learning(self):
        async with httpx.AsyncClient(transport=httpx.ASGITransport(app=app), base_url="http://test") as client:
            upload = await client.post("/api/materials/file", files={
                "file": ("biology.pdf", make_pdf("Plants use sunlight.", "Roots absorb water."), "application/pdf")
            })
            self.assertEqual(upload.status_code, 200, upload.text)
            lesson = await client.post("/api/learn", json={
                "material_id": upload.json()["material_id"], "question": "How do roots absorb water?"
            })
            self.assertEqual(lesson.status_code, 200, lesson.text)
            self.assertEqual(lesson.json()["sources"][0]["page"], "2")
