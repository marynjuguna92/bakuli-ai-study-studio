"""Convert study materials into named passages."""
import io
import re
import subprocess

import httpx
from bs4 import BeautifulSoup
from PIL import Image
from pypdf import PdfReader
from pypdf.errors import PdfReadError
from starlette.concurrency import run_in_threadpool

from bakuli.public_web import MAX_BYTES, PageError, fetch_page


def passages_from_text(text: str, title: str) -> list[dict[str, str]]:
    if len(text) > 200_000 or text.count("\f") >= 500:
        raise ValueError("Please use a shorter study material.")
    pages = text.split("\f")
    passages = []
    for page_number, page in enumerate(pages, 1):
        page = re.sub(r"\s+", " ", page).strip()
        # Keep sentences intact when assembling retrieval passages.
        sentences = re.split(r"(?<=[.!?])\s+", page) if page else []
        chunks = []
        current = ""
        for sentence in sentences:
            if current and len(current) + 1 + len(sentence) > 900:
                chunks.append(current)
                current = ""
            current = (current + " " + sentence).strip()
        if current:
            chunks.append(current)
        for chunk in chunks:
            passage = {"id": f"Source {len(passages) + 1}", "title": title, "text": chunk}
            if len(pages) > 1:
                passage["page"] = str(page_number)
            passages.append(passage)
    if not passages:
        raise ValueError("No readable text was found in this material.")
    return passages


def read_file(data: bytes, filename: str) -> str:
    if len(data) > MAX_BYTES:
        raise ValueError("Please use a file smaller than 5 MB.")
    extension = filename.lower().rsplit(".", 1)[-1]
    if extension == "txt":
        return data.decode("utf-8-sig")
    if extension == "pdf":
        try:
            reader = PdfReader(io.BytesIO(data))
            if reader.is_encrypted:
                raise ValueError("Please use a PDF that can be opened without a password.")
            pages = []
            total = 0
            for page in reader.pages:
                if len(pages) >= 500:
                    raise ValueError("Use a PDF with at most 500 pages.")
                text = page.extract_text() or ""
                total += len(text)
                if total > 200_000:
                    raise ValueError("Please use a shorter study material.")
                pages.append(text)
            if not any(page.strip() for page in pages):
                raise ValueError("This PDF has no selectable text. For scanned pages, upload a PNG or JPEG image.")
            return "\f".join(pages)
        except PdfReadError as exc:
            raise ValueError("This PDF could not be read. Try another PDF.") from exc
    if extension in {"png", "jpg", "jpeg"}:
        try:
            with Image.open(io.BytesIO(data)) as image:
                if image.width * image.height > 12_000_000:
                    raise ValueError("Please resize the image to 12 megapixels or less.")
                image.load()
                buffer = io.BytesIO()
                image.convert("RGB").save(buffer, format="PNG")
            result = subprocess.run(
                ["tesseract", "stdin", "stdout"], input=buffer.getvalue(),
                capture_output=True, timeout=30, check=True,
            )
            return result.stdout.decode("utf-8")
        except ValueError:
            raise
        except FileNotFoundError as exc:
            raise ValueError("Image reading requires Tesseract to be installed.") from exc
        except Exception as exc:
            raise ValueError("The image could not be read. Try a clear PNG or JPEG.") from exc
    raise ValueError("Choose a TXT, PDF, PNG or JPEG file.")


async def read_url(url: str) -> str:
    try:
        data, content_type = await fetch_page(url)
    except httpx.HTTPStatusError as exc:
        raise PageError("The site did not provide this page. Try a public link or upload the text.") from exc
    if content_type == "text/plain":
        return data.decode("utf-8", errors="replace")
    return await run_in_threadpool(_extract_html, data)


def _extract_html(data: bytes) -> str:
    soup = BeautifulSoup(data, "html.parser")
    for element in soup(["script", "style", "nav", "footer"]):
        element.decompose()
    return soup.get_text(" ", strip=True)
