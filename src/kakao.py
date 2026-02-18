from __future__ import annotations

import json
import requests

KAKAO_SEND_ME_URL = "https://kapi.kakao.com/v2/api/talk/memo/default/send"


def send_to_me(access_token: str, text: str, link_url: str) -> None:
    headers = {"Authorization": f"Bearer {access_token}"}
    template_object = {
        "object_type": "text",
        "text": text,
        "link": {"web_url": link_url, "mobile_web_url": link_url},
        "button_title": "Open",
    }
    data = {"template_object": json.dumps(template_object, ensure_ascii=False)}
    resp = requests.post(KAKAO_SEND_ME_URL, headers=headers, data=data, timeout=15)
    if resp.status_code != 200:
        raise RuntimeError(f"Kakao send failed: {resp.status_code} {resp.text}")
