# Psychology CV site and Telegram booking bot

This repository contains a psychologist's one-page CV website and a separate Telegram bot for service information and appointment requests.

## Website

The `julia-cv-site/` folder contains a static HTML site, local images, and contract documents. A small Flask app serves the files. The page also loads fonts and Tailwind from external services, so those parts need an internet connection.

Run it locally:

```bash
cd julia-cv-site
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000`.

## Telegram bot

The `julia-telegram-bot/` folder contains an aiogram 3 bot with service information, consent text, and a multi-step booking flow. It sends booking requests to the configured admin account. Conversation state uses in-memory storage and resets when the process restarts.

Run it locally:

```bash
cd julia-telegram-bot
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
export BOT_TOKEN="your-token"
export ADMIN_ID="your-admin-chat-id"
python bot.py
```

The bot also supports an optional `INSTAGRAM_URL`. Keep real bot tokens out of source control and use only contact details and documents approved by the site owner.

## Stack

Python, Flask, HTML, CSS, JavaScript, aiogram 3.
