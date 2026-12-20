# 🎬 ReelView Bot

A Telegram bot that **tracks and reports** Instagram Reel view progress. Built with Python 3.11+, `python-telegram-bot` (async) and SQLite. The bot interface supports Bangla and English.

> ⚠️ **Fair use policy**
> This bot only tracks the **real, organic views** your Reel earns. It does not generate fake views, use automated viewer accounts, manipulate Instagram metrics or bypass any security measure. It also never uses logins, cookies or private APIs.

---

## ✨ Features

| Area | What you get |
|---|---|
| **Interface** | Inline keyboards, clean navigation, Bangla + English |
| **Reel management** | Submit links, URL validation, public info display, duplicate protection |
| **View targets** | 1,000 / 5,000 / 10,000 / 50,000 / 100,000 / Custom |
| **Progress** | Reel URL, current views, target, remaining, progress bar and percentage, completion status |
| **User dashboard** | Total Reels, completed targets, pending targets, activity history |
| **Admin dashboard** | Total and active users, Reel count, ban/unban, bot settings, broadcast announcements |
| **Database** | SQLite (users, Reels, targets, progress, history) |
| **Engineering** | Async, logging (console + rotating file), error handling, token via `.env` |

### Where do the view counts come from?

Instagram usually hides view counts from logged-out visitors. The bot therefore works like this:

1. **Automatic:** if the public page exposes a view count, the bot reads it (labelled `auto-detected`).
2. **Manual:** otherwise the owner taps **Update Views** and types the number from their own Instagram Insights (labelled `entered by you`).

The bot never guesses a number, and the source is always shown.

---

## 📁 Project structure

```
ReelView-Bot/
├── bot.py                  # Entry point (handler registration, logging)
├── config.py               # Configuration loaded from .env
├── database.py             # SQLite layer (async-safe)
├── texts.py                # All Bangla + English strings
├── utils.py                # Formatting, number parsing, progress maths
├── handlers/
│   ├── common.py           # Access guard (ban/maintenance/admin), respond()
│   ├── start.py            # /start, menu, language, text router
│   ├── reels.py            # Add Reel, targets, refresh, update views, delete
│   ├── dashboard.py        # User dashboard and history
│   └── admin.py            # Admin panel
├── keyboards/
│   └── menus.py            # All inline keyboards
├── services/
│   └── instagram.py        # URL validation + reading public info
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## ⚡ Quick setup (one command)

After cloning, run the setup script. It asks for your bot token and admin ID, writes `.env`, installs everything and starts the bot:

```bash
git clone https://github.com/arshishir49-coder/ReelView-Bot.git
cd ReelView-Bot
bash setup.sh
```

---

## 🚀 Installation (desktop / laptop)

### 1. Get a bot token
1. Open [@BotFather](https://t.me/BotFather) in Telegram and send `/newbot`.
2. Choose a name and a username (the username must end in `bot`).
3. Copy the **token** BotFather gives you.
4. Get your own numeric Telegram ID from [@userinfobot](https://t.me/userinfobot) (send `/start`).

### 2. Set up the project
```bash
git clone https://github.com/arshishir49-coder/ReelView-Bot.git
cd ReelView-Bot

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env               # Windows: copy .env.example .env
```

Open `.env` and fill in:
```env
BOT_TOKEN=1234567890:AAExxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
ADMIN_IDS=123456789
```

### 3. Run the bot
```bash
python bot.py
```
When the console prints `Bot started as @your_bot`, open Telegram and send `/start`. 🎉

> To open the admin panel, send `/admin` from an account listed in `ADMIN_IDS`, or tap **🛠 Admin Panel** in the main menu.

---

## 🐙 Publishing to GitHub

1. Create an empty repository on [github.com/new](https://github.com/new) (do not add a README or .gitignore).
2. In the project folder:

```bash
git init
git add .
git status                  # make sure .env is NOT listed!
git commit -m "Initial commit: ReelView Bot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ReelView-Bot.git
git push -u origin main
```

If Git asks for a password, use a **Personal Access Token** (GitHub → Settings → Developer settings → Personal access tokens), not your account password.

🔐 **Security:** `.env` is listed in `.gitignore`, so it is never uploaded. If a token ever leaks, send `/revoke` to @BotFather immediately and use the new one.

---

## 📱 Deploying on Android with Termux

> Install Termux from **F-Droid** (the Play Store version is outdated).

### 1. Prepare Termux
```bash
pkg update && pkg upgrade -y
pkg install python git nano tmux -y
```

### 2. Download and install the project
```bash
cd ~
git clone https://github.com/arshishir49-coder/ReelView-Bot.git
cd ReelView-Bot

python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

> If cloning asks for a username and password, the repository is private. Make it public, or use a Personal Access Token as the password.

### 3. Configure
```bash
cp .env.example .env
nano .env                         # fill in BOT_TOKEN and ADMIN_IDS
# Save: CTRL+O, Enter. Exit: CTRL+X
```

### 4. Run in the background
```bash
termux-wake-lock                  # keep running when the screen sleeps
tmux new -s reelview
source .venv/bin/activate
python bot.py
```
Press `CTRL+B`, release, then press `D` to detach; the bot keeps running. Re-attach with `tmux attach -t reelview`.

### 5. Auto-start after a phone reboot (optional)
1. Install **Termux:Boot** from F-Droid and open it once.
2. Create the script:
```bash
mkdir -p ~/.termux/boot
nano ~/.termux/boot/reelview.sh
```
```bash
#!/data/data/com.termux/files/usr/bin/sh
termux-wake-lock
cd ~/ReelView-Bot
. .venv/bin/activate
python bot.py >> logs/boot.log 2>&1
```
```bash
chmod +x ~/.termux/boot/reelview.sh
```

### Termux tips
- Set Termux to **Unrestricted / No optimization** in the Android battery settings, or Android may kill the bot.
- To update: `cd ~/ReelView-Bot && git pull && pip install -r requirements.txt`, then restart the bot.
- Back up the database: `cp data/reelview.db ~/storage/shared/reelview-backup.db` (run `termux-setup-storage` once first).

---

## 🔧 Configuration (`.env`)

| Variable | Default | Description |
|---|---|---|
| `BOT_TOKEN` | — | **Required.** Token from @BotFather |
| `ADMIN_IDS` | empty | Comma-separated Telegram IDs of admins |
| `DEFAULT_LANGUAGE` | `bn` | Default language for new users (`bn` / `en`) |
| `DB_PATH` | `data/reelview.db` | SQLite file location |
| `MAX_REELS_PER_USER` | `20` | Default Reel limit per user (admins can change it inside the bot) |
| `REFRESH_COOLDOWN_SECONDS` | `30` | Minimum wait between refreshes of the same Reel |
| `LOG_LEVEL` | `INFO` | `DEBUG` / `INFO` / `WARNING` / `ERROR` |

Logs are written to `logs/bot.log` (rotated automatically).

---

## 🛠 Troubleshooting

| Problem | Fix |
|---|---|
| `BOT_TOKEN is missing` | Create the `.env` file and set your token |
| `/admin` does not work | Check that your numeric ID is in `ADMIN_IDS`, then restart the bot |
| `Conflict: terminated by other getUpdates` | Another instance uses the same token; stop one of them |
| Views always "not available" | Expected: Instagram requires login. Use **Update Views** with your Insights number |
| Bot stops after a while on Termux | Run `termux-wake-lock` and disable battery optimization |

---

## 🧩 Customising

- Text and translations: `texts.py`
- Buttons and menus: `keyboards/menus.py`
- Target options: `TARGETS` in `keyboards/menus.py`
- New features: add a file in `handlers/` and register it in `bot.py`

## 📄 License
Add a license of your choice (for example MIT).
