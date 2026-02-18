# Trend Alert Bot

AI trend digest bot that runs on cron and sends a summary to **Kakao Talk ("send to me")**.

## What It Does
- Pulls updates from RSS sources (OpenAI News, DeepMind Blog, DeepSeek Updates)
- Filters by keywords (optional)
- Sends a concise English digest to Kakao at 09:00 and 17:00 KST (via cron)

## Setup
1. Create a virtualenv and install deps
```bash
cd "Trend Alert Bot"
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Configure env
```bash
cp .env.example .env
```
Fill in:
- `KAKAO_ACCESS_TOKEN`
- `KAKAO_REST_API_KEY`
- `KAKAO_REDIRECT_URI`
- `KAKAO_DEFAULT_LINK_URL` (must be a public URL whose domain is registered in Kakao Product Link)
- `KAKAO_TEXT_MAX` (Kakao text template max; defaults to 200)
- `PUBLIC_BASE_URL` (optional; if set, Open button links to `/latest.html`)

3. (Optional) keywords
Edit `config/keywords.txt` to filter by keywords.

4. Test run
```bash
python -m src.main
```

5. Send to Kakao
```bash
python -m src.main --send
```

## Cron (KST)
Add to crontab:
```bash
crontab -e
```
Then add:
```cron
TZ=Asia/Seoul
0 9 * * * cd /Users/jinwoopark/Trend\ Alert\ Bot && /Users/jinwoopark/Trend\ Alert\ Bot/.venv/bin/python -m src.main --send
0 17 * * * cd /Users/jinwoopark/Trend\ Alert\ Bot && /Users/jinwoopark/Trend\ Alert\ Bot/.venv/bin/python -m src.main --send
```

## Notes
- X/Threads sources are included but disabled by default because they require official API credentials.
- Meta AI Blog does not publish an official RSS feed, so that source is disabled until you supply a valid feed URL.
- Kakao text messages are length-limited; long digests are truncated to fit a single message.
- A static digest page is written to `docs/latest.html` each run.
