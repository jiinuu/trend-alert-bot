from __future__ import annotations

import os
import re
from datetime import datetime
from pathlib import Path

import yaml
from dotenv import load_dotenv

from .formatter import format_digest
from .kakao import send_to_me
from .sources import fetch_rss, load_keywords
from .storage import load_state, save_state, get_seen_ids, update_seen_ids


BASE_DIR = Path(__file__).resolve().parent.parent
CONFIG_PATH = BASE_DIR / "config" / "sources.yaml"
KEYWORDS_PATH = BASE_DIR / "config" / "keywords.txt"


def now_kst() -> datetime:
    # KST is UTC+9. Use local time if TZ is set in environment.
    return datetime.now()


URL_RE = re.compile(r"https?://\\S+")
PUBLIC_DIR = BASE_DIR / "docs"


def clamp_message(text: str, max_len: int) -> str:
    if len(text) <= max_len:
        return text
    head = text[: max(0, max_len - 4)]
    return f"{head}..."


def pick_link_url(text: str, default_url: str) -> str:
    match = URL_RE.search(text)
    if not match:
        return default_url
    url = match.group(0).rstrip(").,;")
    return url or default_url


def write_public_html(items: list[dict], now: datetime, tz_label: str) -> str:
    PUBLIC_DIR.mkdir(parents=True, exist_ok=True)
    out_path = PUBLIC_DIR / "latest.html"

    def esc(s: str) -> str:
        return (
            s.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
        )

    lines: list[str] = [
        "<!doctype html>",
        "<html lang=\"en\">",
        "<head>",
        "<meta charset=\"utf-8\"/>",
        "<meta name=\"viewport\" content=\"width=device-width, initial-scale=1\"/>",
        "<title>AI Trend Alert</title>",
        "<style>",
        "body{font-family:Arial,Helvetica,sans-serif;max-width:900px;margin:40px auto;padding:0 16px;}",
        "h1{font-size:24px;margin-bottom:4px;}",
        "h2{font-size:14px;color:#666;margin-top:0;}",
        "article{border-top:1px solid #eee;padding:14px 0;}",
        "a{color:#0a66c2;text-decoration:none;}",
        "a:hover{text-decoration:underline;}",
        "</style>",
        "</head>",
        "<body>",
        f"<h1>AI Trend Alert ({esc(tz_label)})</h1>",
        f"<h2>{esc(now.strftime('%Y-%m-%d %H:%M'))}</h2>",
    ]

    if not items:
        lines.append("<p>No new items since last run.</p>")
    else:
        for idx, item in enumerate(items, start=1):
            title = esc(item.get("title") or "(no title)")
            url = esc(item.get("url") or "")
            summary = esc(item.get("summary") or "")
            lines.append("<article>")
            if url:
                lines.append(f"<div><strong>{idx}. <a href=\"{url}\">{title}</a></strong></div>")
            else:
                lines.append(f"<div><strong>{idx}. {title}</strong></div>")
            if summary:
                lines.append(f"<div>{summary}</div>")
            lines.append("</article>")

    lines.extend(["</body>", "</html>"])
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return str(out_path)


def main(dry_run: bool = True) -> None:
    load_dotenv(BASE_DIR / ".env")

    max_items_per_source = int(os.getenv("MAX_ITEMS_PER_SOURCE", "5"))
    max_total_items = int(os.getenv("MAX_TOTAL_ITEMS", "20"))
    keyword_mode = os.getenv("KEYWORD_MATCH_MODE", "any")

    access_token = os.getenv("KAKAO_ACCESS_TOKEN", "").strip()
    default_link_url = os.getenv("KAKAO_DEFAULT_LINK_URL", "https://openai.com/news/").strip()
    public_base_url = os.getenv("PUBLIC_BASE_URL", "").strip()
    kakao_text_max = int(os.getenv("KAKAO_TEXT_MAX", "200"))
    if not access_token and not dry_run:
        raise RuntimeError("KAKAO_ACCESS_TOKEN is required for sending messages.")

    keywords = load_keywords(str(KEYWORDS_PATH))

    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    sources = cfg.get("sources", [])

    state = load_state()
    all_items: list[dict] = []

    for src in sources:
        if not src.get("enabled"):
            continue

        src_type = src.get("type")
        src_id = src.get("id")
        if src_type != "rss":
            continue

        seen_ids = set(get_seen_ids(state, src_id))
        items = fetch_rss(src["url"], keywords, seen_ids, max_items_per_source)
        if items:
            update_seen_ids(state, src_id, [i["id"] for i in items])
            all_items.extend(items)

    now = now_kst()
    message = format_digest(all_items, now, "KST", max_total_items)
    write_public_html(all_items, now, "KST")

    if dry_run:
        print(message)
    else:
        link_url = default_link_url
        if public_base_url:
            link_url = public_base_url.rstrip("/") + "/latest.html"
        else:
            link_url = pick_link_url(message, default_link_url)

        message = clamp_message(message, kakao_text_max)
        send_to_me(access_token, message, link_url)

    save_state(state)


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--send", action="store_true", help="Send to Kakao instead of printing.")
    args = parser.parse_args()

    main(dry_run=not args.send)
