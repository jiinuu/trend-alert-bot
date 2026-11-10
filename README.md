# Trend Alert Bot

관심 RSS 소식을 모아 요약하고 카카오톡 나에게 보내기로 전달하는 Python 도구입니다.

- 피드 수집과 선택적 키워드 필터
- 중복 항목 제외와 요약 생성
- 카카오 알림과 상세 HTML 생성

### 시작하기

```sh
pip install -r requirements.txt
python -m src.main
```

기본 실행은 전송 없이 결과를 확인합니다. `config/`에서 소스·키워드를 정하고, [.env.example](.env.example)을 참고해 로컬 카카오 인증을 설정한 뒤 `python -m src.main --send`로 발송합니다.

자동 실행은 별도 스케줄러 설정이 필요합니다. X·Threads 등 기본 비활성 소스는 추가 API 설정 없이 사용할 수 없습니다. 카카오 링크 도메인과 토큰 권한을 확인하고, 인증 정보는 커밋하지 마세요.

[이전 상세 문서](https://github.com/jiinuu/trend-alert-bot/blob/078fa6f681fb0365fa679ae3af01c5c0e4d1f69e/README.md) — 개편 전 기록이며, 현재 안내와 다를 수 있습니다.

---

## English

A Python tool that collects RSS updates, builds a digest, and sends it through Kakao's “send to me” feature.

- Feed collection with optional keyword filtering
- Duplicate filtering and digest formatting
- Kakao messages and a detailed HTML page

```sh
pip install -r requirements.txt
python -m src.main
```

The default run previews without sending. Configure sources/keywords in `config/` and local Kakao credentials using [.env.example](.env.example), then run `python -m src.main --send` to deliver a message.

Recurring execution requires a separate scheduler. Disabled sources such as X and Threads need additional API setup. Check registered link domains and token permissions, and never commit credentials.

[Previous detailed documentation](https://github.com/jiinuu/trend-alert-bot/blob/078fa6f681fb0365fa679ae3af01c5c0e4d1f69e/README.md) — a historical snapshot that may differ from the current guide.
