from __future__ import annotations

from datetime import datetime


def format_digest(items: list[dict], now: datetime, tz_label: str, max_total: int) -> str:
    if not items:
        return f"AI Trend Alert ({tz_label})\nNo new items since last run."

    lines: list[str] = [f"AI Trend Alert ({tz_label})", now.strftime("%Y-%m-%d %H:%M"), ""]
    for idx, item in enumerate(items[:max_total], start=1):
        title = item.get("title") or "(no title)"
        url = item.get("url") or ""
        summary = item.get("summary") or ""
        if summary:
            summary = summary.replace("\n", " ").strip()
            if len(summary) > 200:
                summary = summary[:197] + "..."
        lines.append(f"{idx}. {title}")
        if url:
            lines.append(f"- {url}")
        if summary:
            lines.append(f"- {summary}")
        lines.append("")

    return "\n".join(lines).strip()
