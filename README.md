# 🎬 ReelView Bot

Instagram Reel-এর ভিউ **ট্র্যাক ও রিপোর্ট** করার একটি Telegram বট। Python 3.11+, `python-telegram-bot` (async) এবং SQLite দিয়ে তৈরি। বাংলা ও ইংরেজি দুই ভাষাই সাপোর্ট করে।

> ⚠️ **ন্যায্য ব্যবহার নীতি**
> এই বট শুধু আপনার Reel যে **আসল (অর্গানিক) ভিউ** পায় তা ট্র্যাক করে। এটি ভুয়া ভিউ তৈরি করে না, অটোমেটেড ভিউয়ার অ্যাকাউন্ট ব্যবহার করে না, Instagram-এর মেট্রিক্স ম্যানিপুলেট করে না এবং কোনো নিরাপত্তা ব্যবস্থা এড়ায় না। লগইন, কুকি বা প্রাইভেট API-ও ব্যবহার করে না।

---

## ✨ ফিচার

| বিভাগ | কী আছে |
|---|---|
| **ইন্টারফেস** | ইনলাইন কিবোর্ড, পরিষ্কার নেভিগেশন, বাংলা + English |
| **Reel ম্যানেজমেন্ট** | লিংক জমা, যাচাই (validation), পাবলিক তথ্য দেখানো, ডুপ্লিকেট ঠেকানো |
| **ভিউ লক্ষ্য** | 1,000 / 5,000 / 10,000 / 50,000 / 100,000 / কাস্টম |
| **প্রগ্রেস** | Reel URL, বর্তমান ভিউ, লক্ষ্য, বাকি, শতাংশ বার, সম্পন্ন/চলমান অবস্থা |
| **ইউজার ড্যাশবোর্ড** | মোট Reel, সম্পন্ন লক্ষ্য, চলমান লক্ষ্য, কার্যকলাপের ইতিহাস |
| **অ্যাডমিন ড্যাশবোর্ড** | মোট/সক্রিয় ইউজার, Reel সংখ্যা, ইউজার ব্যান/আনব্যান, সেটিংস, ব্রডকাস্ট |
| **ডাটাবেস** | SQLite (ইউজার, Reel, লক্ষ্য, প্রগ্রেস, ইতিহাস) |
| **প্রযুক্তি** | async, লগিং (ফাইল + কনসোল), এরর হ্যান্ডলিং, `.env` দিয়ে টোকেন |

### ভিউ সংখ্যা কীভাবে আসে?

Instagram বেশিরভাগ সময় লগইন ছাড়া ভিউ সংখ্যা দেখায় না। তাই বট এভাবে কাজ করে:

1. **স্বয়ংক্রিয়:** পাবলিক পেজে সংখ্যা পাওয়া গেলে বট নিজেই পড়ে নেয় (`(স্বয়ংক্রিয়ভাবে পাওয়া)` লেবেল)।
2. **ম্যানুয়াল:** না পেলে **✍️ ভিউ আপডেট** বাটনে চেপে Instagram **Insights**-এর সংখ্যাটি লিখে দিতে হয় (`(আপনার দেওয়া)` লেবেল)।

বট কখনও আন্দাজে ভিউ দেখায় না — উৎস সবসময় লেবেলে লেখা থাকে।

---

## 📁 প্রজেক্ট স্ট্রাকচার

```
ReelView-Bot/
├── bot.py                  # এন্ট্রি পয়েন্ট (হ্যান্ডলার রেজিস্ট্রেশন, লগিং)
├── config.py               # .env থেকে কনফিগারেশন
├── database.py             # SQLite লেয়ার (async-safe)
├── texts.py                # বাংলা + English সব টেক্সট
├── utils.py                # ফরম্যাটিং, সংখ্যা পার্সিং, প্রগ্রেস হিসাব
├── handlers/
│   ├── common.py           # গার্ড (ban/maintenance/admin), respond()
│   ├── start.py            # /start, মেনু, ভাষা, টেক্সট রাউটার
│   ├── reels.py            # Reel যোগ, লক্ষ্য, রিফ্রেশ, ভিউ আপডেট, মুছুন
│   ├── dashboard.py        # ইউজার ড্যাশবোর্ড ও ইতিহাস
│   └── admin.py            # অ্যাডমিন প্যানেল
├── keyboards/
│   └── menus.py            # সব ইনলাইন কিবোর্ড
├── services/
│   └── instagram.py        # URL যাচাই + পাবলিক তথ্য পড়া
├── requirements.txt
├── .env.example
├── .gitignore
└── README.md
```

---

## 🚀 ইনস্টলেশন (কম্পিউটার)

### ১) বট টোকেন নিন
1. Telegram-এ [@BotFather](https://t.me/BotFather) খুলুন → `/newbot`।
2. নাম ও ইউজারনেম দিন (ইউজারনেম `bot` দিয়ে শেষ হতে হবে)।
3. যে **টোকেন** দেবে সেটি কপি করুন।
4. আপনার নিজের Telegram ID জানতে [@userinfobot](https://t.me/userinfobot) থেকে `/start` দিন।

### ২) প্রজেক্ট চালু করুন
```bash
git clone https://github.com/YOUR_USERNAME/ReelView-Bot.git
cd ReelView-Bot

python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env               # Windows: copy .env.example .env
```

`.env` ফাইল খুলে লিখুন:
```env
BOT_TOKEN=1234567890:AAExxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
ADMIN_IDS=123456789
```

বট চালান:
```bash
python bot.py
```
কনসোলে `Bot started as @your_bot` দেখলে Telegram-এ গিয়ে `/start` দিন। 🎉

> অ্যাডমিন প্যানেল খুলতে `ADMIN_IDS`-এ থাকা অ্যাকাউন্ট থেকে `/admin` দিন বা মেনুর **🛠 অ্যাডমিন প্যানেল** চাপুন।

---

## 🐙 GitHub-এ আপলোড

1. [github.com/new](https://github.com/new)-এ গিয়ে `ReelView-Bot` নামে একটি রিপোজিটরি বানান (README/gitignore যোগ করবেন না)।
2. প্রজেক্ট ফোল্ডারে:

```bash
git init
git add .
git status                  # নিশ্চিত হন .env তালিকায় নেই!
git commit -m "Initial commit: ReelView Bot"
git branch -M main
git remote add origin https://github.com/YOUR_USERNAME/ReelView-Bot.git
git push -u origin main
```

🔐 **নিরাপত্তা:** `.env` ফাইল `.gitignore`-এ আছে, তাই আপলোড হবে না। ভুলে টোকেন পাবলিক হয়ে গেলে সঙ্গে সঙ্গে @BotFather-এ `/revoke` দিয়ে নতুন টোকেন নিন।

---

## 📱 Android Termux-এ ডিপ্লয়

> Termux **F-Droid** থেকে ইনস্টল করুন (Play Store-এর ভার্সন পুরনো)।

### ১) প্রস্তুতি
```bash
pkg update && pkg upgrade -y
pkg install python git nano tmux -y
termux-setup-storage              # দরকার হলে স্টোরেজ পারমিশন
```

### ২) প্রজেক্ট নামান ও ইনস্টল করুন
```bash
cd ~
git clone https://github.com/YOUR_USERNAME/ReelView-Bot.git
cd ReelView-Bot

python -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

### ৩) কনফিগারেশন
```bash
cp .env.example .env
nano .env                         # BOT_TOKEN ও ADMIN_IDS লিখুন
# সেভ: CTRL+O → Enter, বের হওয়া: CTRL+X
```

### ৪) চালু করুন (ব্যাকগ্রাউন্ডে)
```bash
termux-wake-lock                  # ফোন স্লিপে গেলেও যেন বন্ধ না হয়
tmux new -s reelview
source .venv/bin/activate
python bot.py
```
`CTRL+B` চেপে ছেড়ে দিয়ে `D` চাপলে বট ব্যাকগ্রাউন্ডে চলতে থাকবে। আবার দেখতে: `tmux attach -t reelview`।

### ৫) ফোন রিস্টার্টে অটো-স্টার্ট (ঐচ্ছিক)
1. F-Droid থেকে **Termux:Boot** ইনস্টল করে একবার খুলুন।
2. স্ক্রিপ্ট বানান:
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

### 💡 Termux টিপস
- ব্যাটারি সেটিংসে Termux-কে **Unrestricted / No optimization** করে দিন, নইলে Android বট বন্ধ করে দিতে পারে।
- আপডেট নিতে: `cd ~/ReelView-Bot && git pull && pip install -r requirements.txt`, তারপর বট রিস্টার্ট।
- ডাটাবেস ব্যাকআপ: `cp data/reelview.db ~/storage/shared/reelview-backup.db`

---

## 🔧 কনফিগারেশন তালিকা (`.env`)

| ভ্যারিয়েবল | ডিফল্ট | বিবরণ |
|---|---|---|
| `BOT_TOKEN` | — | **আবশ্যক।** @BotFather-এর টোকেন |
| `ADMIN_IDS` | খালি | কমা দিয়ে আলাদা অ্যাডমিন ID |
| `DEFAULT_LANGUAGE` | `bn` | নতুন ইউজারের ডিফল্ট ভাষা (`bn`/`en`) |
| `DB_PATH` | `data/reelview.db` | SQLite ফাইলের পথ |
| `MAX_REELS_PER_USER` | `20` | প্রতি ইউজারে সর্বোচ্চ Reel (বটের ভেতর থেকেও বদলানো যায়) |
| `REFRESH_COOLDOWN_SECONDS` | `30` | একই Reel দ্রুত বারবার রিফ্রেশ ঠেকায় |
| `LOG_LEVEL` | `INFO` | `DEBUG` / `INFO` / `WARNING` / `ERROR` |

লগ ফাইল: `logs/bot.log` (অটো-রোটেট হয়)।

---

## 🛠 সমস্যা সমাধান

| সমস্যা | সমাধান |
|---|---|
| `BOT_TOKEN is missing` | `.env` ফাইল বানিয়ে টোকেন বসান |
| `/admin` কাজ করছে না | `ADMIN_IDS`-এ আপনার সঠিক সংখ্যার ID আছে কিনা দেখুন, বট রিস্টার্ট দিন |
| `Conflict: terminated by other getUpdates` | একই টোকেনে দুটি বট চলছে — একটি বন্ধ করুন |
| ভিউ সবসময় "পাওয়া যায়নি" | স্বাভাবিক — Instagram লগইন চায়। **✍️ ভিউ আপডেট** দিয়ে Insights-এর সংখ্যা দিন |
| Termux-এ কিছুক্ষণ পর বট বন্ধ | `termux-wake-lock` দিন ও ব্যাটারি অপ্টিমাইজেশন বন্ধ করুন |

---

## 🧩 কাস্টমাইজ

- নতুন লেখা/ভাষা: `texts.py`
- বাটন ও মেনু: `keyboards/menus.py`
- লক্ষ্যের তালিকা: `keyboards/menus.py`-এর `TARGETS`
- নতুন ফিচার: `handlers/`-এ ফাইল যোগ করে `bot.py`-এ রেজিস্টার করুন

## 📄 লাইসেন্স
আপনার পছন্দমতো লাইসেন্স যোগ করুন (যেমন MIT)।
