# Bulb Doomsday Panel

## Deploy
- Start: `gunicorn app:app --bind 0.0.0.0:$PORT --workers 2 --threads 4 --timeout 120`
- Env optional:
  - `BULB_AUTH_KEY=Wolf` (default Wolf)
  - `DATA_DIR=/data` (persistent volume)
  - `BULB_CHECK_WORKERS=64`
  - `BULB_POLL_SECONDS=8`

## Features
- Mass checker up to 1,000 Firebase URLs (live/dead report)
- Online / offline device tabs
- Live SMS feed (numbers never hidden)
- Export online devices (txt)
- Bulk import + prune dead panels
