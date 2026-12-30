"""Convert study materials into named passages."""
import io
import re
import subprocess

import httpx
from bs4 import BeautifulSoup
from PIL import Image
from pypdf import PdfReader
from pypdf.errors import PdfReadError

MAX_BYTES = 5_000_000


def passages_from_text(text: str, title: str) -> list[dict[str, str]]:
    pages = text.split("\f")
    if sum(len(page) for page in pages) > 200_000:
        raise ValueError("Please use a shorter study material.")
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
                image.load()
                buffer = io.BytesIO()
                image.convert("RGB").save(buffer, format="PNG")
            result = subprocess.run(
                ["tesseract", "stdin", "stdout"], input=buffer.getvalue(),
                capture_output=True, timeout=30, check=True,
            )
            return result.stdout.decode("utf-8")
        except FileNotFoundError as exc:
            raise ValueError("Image reading requires Tesseract to be installed.") from exc
        except Exception as exc:
            raise ValueError("The image could not be read. Try a clear PNG or JPEG.") from exc
    raise ValueError("Choose a TXT, PDF, PNG or JPEG file.")


async def read_url(url: str) -> str:
    if not url.startswith(("https://", "http://")):
        raise ValueError("Enter a full HTTP or HTTPS web page URL.")
    async with httpx.AsyncClient(follow_redirects=True, timeout=20) as client:
        async with client.stream("GET", url) as response:
            response.raise_for_status()
            data = bytearray()
            async for chunk in response.aiter_bytes():
                data.extend(chunk)
                if len(data) > MAX_BYTES:
                    raise ValueError("The web page is larger than 5 MB.")
            content_type = response.headers.get("content-type", "")
    if "text/html" in content_type:
        soup = BeautifulSoup(bytes(data), "html.parser")
        for element in soup(["script", "style", "nav", "footer"]):
            element.decompose()
        return soup.get_text(" ", strip=True)
    if "text/plain" in content_type:
        return bytes(data).decode("utf-8", errors="replace")
    raise ValueError("Use a web page or plain-text URL.")
