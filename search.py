"""Collects information from Wikipedia and the wider web."""
import logging
import re
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import quote

import requests
from bs4 import BeautifulSoup
from ddgs import DDGS

HEADERS = {"User-Agent": "AskWeb student project (contact: local)"}
log = logging.getLogger(__name__)


def wikipedia(query, count=2):
    """Intro text of the best matching Wikipedia articles."""
    reply = requests.get(
        "https://en.wikipedia.org/w/api.php",
        params={"action": "query", "generator": "search", "gsrsearch": query, "gsrlimit": count,
                "prop": "extracts", "exintro": 1, "explaintext": 1, "exlimit": count,
                "format": "json", "redirects": 1},
        headers=HEADERS, timeout=6,
    )
    pages = sorted(reply.json().get("query", {}).get("pages", {}).values(), key=lambda p: p.get("index", 0))
    return [
        {"title": p["title"] + " (Wikipedia)",
         "url": "https://en.wikipedia.org/wiki/" + quote(p["title"].replace(" ", "_")),
         "snippet": p.get("extract", "")[:200], "text": p.get("extract", "")[:2000]}
        for p in pages if p.get("extract")
    ]


def fetch_text(url, limit=1500):
    """Readable text of a web page (empty if it cannot be read)."""
    try:
        reply = requests.get(url, headers=HEADERS, timeout=6)
        if "text/html" not in reply.headers.get("content-type", ""):
            return ""
        soup = BeautifulSoup(reply.text, "html.parser")
        for tag in soup(["script", "style", "nav", "footer", "header", "aside", "form"]):
            tag.decompose()
        return re.sub(r"\s+", " ", soup.get_text(" ")).strip()[:limit]
    except requests.RequestException:
        return ""


def web(query, count=4):
    with DDGS() as engine:
        hits = [h for h in engine.text(query, max_results=count) if h.get("href", "").startswith("http")]
    with ThreadPoolExecutor(max_workers=5) as pool:
        pages = list(pool.map(lambda h: fetch_text(h["href"]), hits))
    return [{"title": h["title"], "url": h["href"], "snippet": h["body"], "text": page or h["body"]}
            for h, page in zip(hits, pages)]


def search(query):
    """Wikipedia first, then the web. One source failing never stops the other."""
    results, seen = [], set()
    for getter in (wikipedia, web):
        try:
            for item in getter(query):
                if item["url"] not in seen:
                    seen.add(item["url"])
                    results.append(item)
        except Exception as err:
            log.warning("%s search failed: %s", getter.__name__, err)
            continue
    return results