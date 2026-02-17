# Uzbek Group Joke Bot (aiogram + OpenRouter)

## Setup
1. Create and activate venv.
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Copy env template:
   ```bash
   cp .env.example .env
   ```
4. Fill `.env` values:
   - `BOT_TOKEN`
   - `OPENROUTER_API_KEY`
   - `ADMIN_IDS` (comma-separated Telegram user ids)

## Run
```bash
python main.py
```

## Commands
- `/joke <name>` in group: generate Uzbek rhymed roast.
- `/group_on` and `/group_off` in group: only users from `ADMIN_IDS`.
- `/admin` in private chat: admin panel for global bot toggle and stats.
