from __future__ import annotations

import re
from datetime import datetime
from typing import Iterable

import feedparser


def load_keywords(path: str) -> list[str]:
    with open(path, "r", encoding="utf-8") as f:
        raw = [line.strip() for line in f.readlines()]
    return [line for line in raw if line and not line.startswith("#")]


def match_keywords(text: str, keywords: list[str], mode: str = "any") -> bool:
    if not keywords:
        return True
    lowered = text.lower()
    hits = [kw.lower() in lowered for kw in keywords]
    return all(hits) if mode == "all" else any(hits)


def fetch_rss(url: str, keywords: list[str], seen_ids: set[str], max_items: int) -> list[dict]:
    feed = feedparser.parse(url)
    items: list[dict] = []
    for entry in feed.entries:
        entry_id = entry.get("id") or entry.get("link") or entry.get("title")
        if not entry_id or entry_id in seen_ids:
            continue

        title = entry.get("title", "")
        summary = entry.get("summary", "") or entry.get("description", "")
        text_blob = f"{title}\n{summary}"
        if not match_keywords(text_blob, keywords):
            continue

        items.append(
            {
                "id": entry_id,
                "title": title,
                "url": entry.get("link", ""),
                "summary": strip_html(summary),
                "source": feed.feed.get("title", "") or "RSS",
            }
        )
        if len(items) >= max_items:
            break

    return items


def strip_html(text: str) -> str:
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()
