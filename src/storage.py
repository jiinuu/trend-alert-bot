from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Dict


STATE_PATH = Path(__file__).resolve().parent.parent / "data" / "state.json"


def load_state() -> Dict[str, Any]:
    if not STATE_PATH.exists():
        return {"sources": {}}
    try:
        return json.loads(STATE_PATH.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {"sources": {}}


def save_state(state: Dict[str, Any]) -> None:
    STATE_PATH.parent.mkdir(parents=True, exist_ok=True)
    STATE_PATH.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")


def get_seen_ids(state: Dict[str, Any], source_id: str) -> list[str]:
    return state.get("sources", {}).get(source_id, {}).get("seen_ids", [])


def update_seen_ids(state: Dict[str, Any], source_id: str, new_ids: list[str], limit: int = 200) -> None:
    state.setdefault("sources", {}).setdefault(source_id, {})
    seen = state["sources"][source_id].get("seen_ids", [])
    merged = list(dict.fromkeys(new_ids + seen))
    state["sources"][source_id]["seen_ids"] = merged[:limit]
