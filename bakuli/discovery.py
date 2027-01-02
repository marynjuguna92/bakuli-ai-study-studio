"""Find study resources and explain their relevance to a learning topic."""
import asyncio
import html
import json
import os
import re
import xml.etree.ElementTree as ET

import httpx
from bs4 import BeautifulSoup

from bakuli.public_web import bounded_body
from bakuli.text import words

ATOM = {"a": "http://www.w3.org/2005/Atom"}
SEARCH_WORDS = {"find", "resources", "resource", "study", "learn", "learning", "about", "papers", "please"}

# Descriptions are original summaries of the linked course pages.
CURATED = [
    {"title": "Introduction to Deep Learning", "url": "https://ocw.mit.edu/courses/6-s191-introduction-to-deep-learning-january-iap-2020/",
     "summary": "An MIT course introducing deep learning and neural networks. It explores applications in language and vision and includes practical work with neural network models.",
     "source": "Curated · MIT OpenCourseWare", "authors": "", "published": ""},
    {"title": "Introduction to Machine Learning", "url": "https://www.ocw.mit.edu/courses/6-036-introduction-to-machine-learning-fall-2020/",
     "summary": "This undergraduate course covers machine learning models for prediction, including generalization, classification and reinforcement learning.",
     "source": "Curated · MIT OpenCourseWare", "authors": "", "published": ""},
    {"title": "Linear Algebra", "url": "https://www.ocw.mit.edu/courses/18-06sc-linear-algebra-fall-2011/",
     "summary": "This independent study course covers matrices, linear systems and vector spaces. It includes lectures, practice problems and solutions.",
     "source": "Curated · MIT OpenCourseWare", "authors": "", "published": ""},
    {"title": "Biology 2e: Introduction", "url": "https://openstax.org/books/biology-2e/pages/1-introduction",
     "summary": "The opening chapter introduces biology and the themes used to study living systems. It provides a starting point for exploring the science of life.",
     "source": "Curated · OpenStax", "authors": "", "published": ""},
    {"title": "Psychology 2e: Psychological Research", "url": "https://openstax.org/books/psychology-2e/pages/2-introduction",
     "summary": "This chapter introduces psychological research and approaches to studying behavior. It provides context for learning how psychologists investigate questions.",
     "source": "Curated · OpenStax", "authors": "", "published": ""},
]


def clean_text(value: str) -> str:
    return re.sub(r"\s+", " ", html.unescape(BeautifulSoup(value, "html.parser").get_text(" ", strip=True))).strip()


def query_terms(topic: str) -> list[str]:
    return list(dict.fromkeys(
        word for word in re.findall(r"[a-z0-9]+", topic.lower())
        if word in words(topic) and word not in SEARCH_WORDS
    ))[:6]


def rank_resources(resources: list[dict], topic: str) -> list[dict]:
    terms = set(query_terms(topic))
    ranked = []
    seen = set()
    for resource in resources:
        if not resource["url"] or resource["url"] in seen or not resource["summary"]:
            continue
        seen.add(resource["url"])
        title_hits = terms & words(resource["title"])
        summary_hits = terms & words(resource["summary"])
        matched = sorted(title_hits | summary_hits)
        if not matched:
            continue
        reason = "Matches your topic through " + ", ".join(matched[:4]) + "."
        ranked.append((2 * len(title_hits) + len(summary_hits), {**resource, "reason": reason}))
    return [resource for _, resource in sorted(ranked, key=lambda item: item[0], reverse=True)[:5]]


def parse_arxiv(xml: str) -> list[dict]:
    root = ET.fromstring(xml)
    results = []
    for entry in root.findall("a:entry", ATOM):
        get = lambda tag: clean_text(entry.findtext("a:" + tag, default="", namespaces=ATOM))
        url = get("id").replace("http://arxiv.org/", "https://arxiv.org/")
        if not url.startswith("https://arxiv.org/abs/"):
            continue
        authors = [clean_text(a.findtext("a:name", default="", namespaces=ATOM))
                   for a in entry.findall("a:author", ATOM)]
        results.append({"title": get("title"), "url": url, "summary": get("summary"),
                        "authors": ", ".join(authors[:4]), "published": get("published")[:10],
                        "source": "arXiv preprint"})
    return results


async def _search(client, endpoint, params, headers=None):
    # Callers supply fixed provider URLs. Never forward a search token to a redirect.
    async with client.stream("GET", endpoint, params=params,
                             headers={"Accept-Encoding": "identity", **(headers or {})}) as response:
        response.raise_for_status()
        return await bounded_body(response)


async def discover_resources(topic: str) -> dict:
    terms = query_terms(topic)
    if not terms:
        raise ValueError("Enter a specific study topic.")
    key = os.environ.get("BRAVE_SEARCH_API_KEY")
    try:
        async with asyncio.timeout(15), httpx.AsyncClient(timeout=15, follow_redirects=False) as client:
            if key:
                payload = await _search(client, "https://api.search.brave.com/res/v1/web/search",
                                            params={"q": topic, "count": 15},
                                            headers={"X-Subscription-Token": key, "Accept": "application/json"})
                resources = [{"title": clean_text(item.get("title", "")), "url": item.get("url", ""),
                              "summary": clean_text(item.get("description", "")), "authors": "",
                              "published": "", "source": "Web search result"}
                             for item in json.loads(payload).get("web", {}).get("results", [])
                             if item.get("url", "").startswith(("https://", "http://"))]
            else:
                payload = await _search(client, "https://export.arxiv.org/api/query", params={
                    "search_query": " AND ".join("all:" + term for term in terms),
                    "start": 0, "max_results": 15, "sortBy": "relevance"})
                resources = parse_arxiv(payload.decode("utf-8"))
    except (httpx.HTTPError, TimeoutError, ET.ParseError, ValueError):
        return {"resources": rank_resources(CURATED, topic), "mode": "curated",
                "notice": "Live search is unavailable. Showing matching curated resources instead."}
    return {"resources": rank_resources(resources, topic), "mode": "live",
            "notice": "Online search complete."}
