#!/usr/bin/env bash
# One-step setup for ReelView Bot (works on Termux, Linux and macOS).
# Usage:  bash setup.sh
set -e
cd "$(dirname "$0")"

echo "=== ReelView Bot setup ==="

# 1) Ask for the two required values
read -r -p "Bot token (from @BotFather): " TOKEN
until [[ "$TOKEN" =~ ^[0-9]+:[A-Za-z0-9_-]+$ ]]; do
  read -r -p "That doesn't look like a bot token. Try again: " TOKEN
done

read -r -p "Admin Telegram ID (from @userinfobot): " ADMIN
until [[ "$ADMIN" =~ ^[0-9]+(,[0-9]+)*$ ]]; do
  read -r -p "The ID must be digits only (use commas for several). Try again: " ADMIN
done

# 2) Write .env
[ -f .env ] || cp .env.example .env
sed -i "s|^BOT_TOKEN=.*|BOT_TOKEN=$TOKEN|" .env
sed -i "s|^ADMIN_IDS=.*|ADMIN_IDS=$ADMIN|" .env
echo "✔ .env saved"

# 3) Virtual environment + dependencies
[ -d .venv ] || python3 -m venv .venv 2>/dev/null || python -m venv .venv
# shellcheck disable=SC1091
. .venv/bin/activate
pip install --upgrade pip -q
pip install -r requirements.txt -q
echo "✔ Dependencies installed"

# 4) Start
command -v termux-wake-lock >/dev/null 2>&1 && termux-wake-lock
read -r -p "Start the bot now? [Y/n] " GO
if [[ "${GO:-Y}" =~ ^[Nn]$ ]]; then
  echo "Later, start it with:  source .venv/bin/activate && python bot.py"
else
  exec python bot.py
fi
