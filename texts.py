"""All user-facing strings, in Bangla (bn) and English (en).

Use `t(lang, "key", name=value)`. Values passed in must already be HTML-escaped
(see utils.esc) because messages are sent with parse_mode=HTML.
"""
from __future__ import annotations

TEXTS: dict[str, dict[str, str]] = {
    # ===================================================================== EN
    "en": {
        "choose_language": "🌐 <b>Welcome! / স্বাগতম!</b>\n\nPlease choose your language.\nঅনুগ্রহ করে আপনার ভাষা বেছে নিন।",
        "lang_set": "✅ Language set to <b>English</b>.",
        "welcome": (
            "👋 <b>Hello, {name}!</b>\n\n"
            "Welcome to <b>ReelView Bot</b> — your personal tracker for Instagram Reel views.\n\n"
            "📌 Add your Reel, set a view goal and watch your progress grow.\n\n"
            "<i>This bot only tracks real, organic views. It never creates fake views.</i>\n\n"
            "Choose an option below 👇"
        ),
        "main_menu": "🏠 <b>Main menu</b>\nChoose an option from the keyboard below 👇",
        "help": (
            "ℹ️ <b>How it works</b>\n\n"
            "1️⃣ Tap <b>Add Reel</b> and send your public Instagram Reel link.\n"
            "2️⃣ Pick a view target (1K, 5K, 10K, 50K, 100K or custom).\n"
            "3️⃣ The bot shows your progress. If Instagram does not share the view count publicly, "
            "tap <b>Update Views</b> and enter the number from your Instagram Insights.\n\n"
            "🛡 <b>Fair use:</b> ReelView Bot only <i>tracks</i> views your Reel earns organically. "
            "It does not generate views, use viewer accounts or bypass Instagram.\n\n"
            "<b>Commands</b>\n"
            "/start — main menu\n"
            "/menu — main menu\n"
            "/cancel — cancel the current action\n"
            "/help — this help"
        ),
        "ask_url": (
            "🔗 <b>Send your Instagram Reel link</b>\n\n"
            "Example:\n<code>https://www.instagram.com/reel/ABC123xyz/</code>\n\n"
            "The Reel must be public."
        ),
        "invalid_url": (
            "❌ That doesn't look like a valid Instagram Reel link.\n\n"
            "Please send a link like:\n<code>https://www.instagram.com/reel/ABC123xyz/</code>\n\n"
            "Tip: in Instagram, tap ••• → <b>Copy link</b>."
        ),
        "fetching": "⏳ Checking your Reel…",
        "fetching_short": "⏳ Refreshing…",
        "reel_added": "✅ <b>Reel added!</b>",
        "duplicate": "ℹ️ You have already added this Reel.",
        "limit_reached": "⚠️ You've reached the limit of <b>{limit}</b> Reels. Delete one to add a new one.",
        "choose_target": "🎯 <b>Choose your view target:</b>",
        "ask_custom": (
            "✍️ Send your custom target as a number (for example <code>25000</code> or <code>25k</code>).\n\n"
            "Allowed range: {min} – {max}."
        ),
        "invalid_number": "❌ Please send a valid number, for example <code>1500</code> or <code>1.5k</code>.",
        "out_of_range": "❌ The number must be between {min} and {max}.",
        "target_set": "🎯 Target saved: <b>{target}</b> views.",
        "reel_title_line": "📝 {title}\n",
        "reel_card": (
            "🎬 <b>Reel</b> <code>{code}</code>\n"
            "{title_line}"
            "🔗 {url}\n"
            "👤 Author: {author}\n\n"
            "👁 Current views: <b>{current}</b> {source}\n"
            "🎯 Target views: <b>{target}</b>\n"
            "📉 Remaining: <b>{remaining}</b>\n\n"
            "{bar} <b>{pct}%</b>\n"
            "📌 Status: {status}"
        ),
        "not_set": "not set",
        "unknown": "unknown",
        "src_auto": "(auto-detected)",
        "src_manual": "(entered by you)",
        "src_none": "(not available)",
        "status_no_target": "⚪ No target set",
        "status_pending": "⏳ In progress",
        "status_completed": "✅ Completed",
        "note_no_views": (
            "ℹ️ Instagram doesn't share the view count for this Reel publicly. "
            "Tap <b>Update Views</b> and enter the number from your Instagram Insights."
        ),
        "no_reels": "📭 You haven't added any Reels yet.",
        "reels_title": "📋 <b>My Reels</b> — page {page}/{pages}\nTap a Reel to see details.",
        "ask_views": (
            "✍️ Send the current view count from your Instagram Insights "
            "(for example <code>1520</code> or <code>1.5k</code>)."
        ),
        "views_updated": "✅ Views updated.",
        "views_refreshed": "✅ Views refreshed from the public page.",
        "views_unavailable": (
            "ℹ️ Instagram doesn't share views for this Reel publicly right now. "
            "Use <b>Update Views</b> to enter them yourself."
        ),
        "completed_congrats": "🎉 <b>Congratulations!</b> You've reached your target!",
        "deleted": "🗑 Reel deleted.",
        "confirm_delete": "⚠️ Delete this Reel from your list? This cannot be undone.",
        "not_found": "❌ Reel not found.",
        "cooldown": "⏱ Please wait {seconds}s before refreshing again.",
        "dashboard": (
            "📊 <b>My Dashboard</b>\n\n"
            "🎬 Submitted Reels: <b>{total}</b>\n"
            "✅ Completed targets: <b>{completed}</b>\n"
            "⏳ Pending targets: <b>{pending}</b>\n"
            "👁 Total views tracked: <b>{views}</b>\n\n"
            "🕒 Member since: {joined}"
        ),
        "history_title": "🕘 <b>Recent activity</b>\n\n{items}",
        "history_empty": "No activity yet.",
        "act_reel_added": "Reel added",
        "act_target_set": "Target set",
        "act_views_updated": "Views updated",
        "act_reel_deleted": "Reel deleted",
        "act_lang_changed": "Language changed",
        "banned": "🚫 Your access to this bot has been restricted.",
        "maintenance": "🛠 The bot is under maintenance. Please try again later.",
        "error_generic": "⚠️ Something went wrong. Please try again.",
        "not_admin": "⛔ Admins only.",
        "cancelled": "❎ Cancelled.",
        "hint_unknown": "🤔 I didn't understand that. Use the menu below, or send an Instagram Reel link.",
        # ---- admin
        "admin_panel": "🛠 <b>Admin Panel</b>\n\nChoose a section:",
        "admin_stats": (
            "📈 <b>Bot statistics</b>\n\n"
            "👥 Total users: <b>{total_users}</b>\n"
            "🟢 Active users (7 days): <b>{active_users}</b>\n"
            "🆕 New today: <b>{new_today}</b>\n"
            "🚫 Banned: <b>{banned_users}</b>\n\n"
            "🎬 Submitted Reels: <b>{total_reels}</b>\n"
            "✅ Completed: <b>{completed_reels}</b>\n"
            "⏳ Pending: <b>{pending_reels}</b>\n"
            "⚡ Actions today: <b>{activity_today}</b>"
        ),
        "admin_users_title": "👥 <b>Users</b> — page {page}/{pages}\nTap a user to manage.",
        "admin_user": (
            "👤 <b>{name}</b>\n"
            "ID: <code>{uid}</code>\n"
            "Username: {username}\n"
            "Language: {lang}\n"
            "Joined: {joined}\n"
            "Last active: {last}\n"
            "Reels: <b>{reels}</b> (✅ {completed})\n"
            "Status: {status}"
        ),
        "user_active": "🟢 Active",
        "user_banned": "🚫 Banned",
        "ban_done": "🚫 User <code>{uid}</code> banned.",
        "unban_done": "✅ User <code>{uid}</code> unbanned.",
        "cannot_ban_admin": "⛔ You can't ban an admin.",
        "ask_user_id": "🔎 Send the Telegram user ID.",
        "user_not_found": "❌ User not found.",
        "admin_settings": (
            "⚙️ <b>Bot settings</b>\n\n"
            "🛠 Maintenance mode: <b>{maintenance}</b>\n"
            "🎬 Max Reels per user: <b>{max_reels}</b>"
        ),
        "on": "ON",
        "off": "OFF",
        "ask_max_reels": "✍️ Send the new maximum number of Reels per user (1–500).",
        "setting_saved": "✅ Setting saved.",
        "ask_broadcast": (
            "📢 Send the announcement text. It will be delivered to all active users as plain text.\n\n"
            "Send /cancel to abort."
        ),
        "broadcast_preview": "📢 <b>Preview</b>\n\n{text}\n\n— will be sent to <b>{count}</b> users. Send now?",
        "broadcast_started": "🚀 Broadcast started… I'll message you when it's done.",
        "broadcast_done": "📢 <b>Broadcast finished</b>\n\n✅ Delivered: <b>{ok}</b>\n❌ Failed: <b>{fail}</b>",
        # ---- buttons
        "btn_add": "➕ Add Reel",
        "btn_my_reels": "📋 My Reels",
        "btn_dashboard": "📊 Dashboard",
        "btn_language": "🌐 Language",
        "btn_help": "ℹ️ Help",
        "btn_admin": "🛠 Admin Panel",
        "btn_back": "⬅️ Back",
        "btn_home": "🏠 Main Menu",
        "btn_cancel": "❌ Cancel",
        "btn_refresh": "🔄 Refresh",
        "btn_set_views": "✍️ Update Views",
        "btn_change_target": "🎯 Change Target",
        "btn_delete": "🗑 Delete",
        "btn_confirm_delete": "✅ Yes, delete",
        "btn_history": "🕘 History",
        "btn_custom": "✍️ Custom Views",
        "btn_views": "{n} Views",
        "btn_open": "🔗 Open on Instagram",
        "btn_a_stats": "📈 Statistics",
        "btn_a_users": "👥 Users",
        "btn_a_settings": "⚙️ Settings",
        "btn_a_broadcast": "📢 Broadcast",
        "btn_a_find": "🔎 Find user",
        "btn_ban": "🚫 Ban",
        "btn_unban": "✅ Unban",
        "btn_maint": "🛠 Toggle maintenance",
        "btn_maxreels": "🎬 Set max Reels",
        "btn_send": "🚀 Send now",
    },
    # ===================================================================== BN
    "bn": {
        "choose_language": "🌐 <b>স্বাগতম! / Welcome!</b>\n\nঅনুগ্রহ করে আপনার ভাষা বেছে নিন।\nPlease choose your language.",
        "lang_set": "✅ ভাষা <b>বাংলা</b> সেট করা হয়েছে।",
        "welcome": (
            "👋 <b>হ্যালো, {name}!</b>\n\n"
            "<b>ReelView Bot</b>-এ স্বাগতম — আপনার Instagram Reel-এর ভিউ ট্র্যাক করার ব্যক্তিগত সহকারী।\n\n"
            "📌 আপনার Reel যোগ করুন, ভিউ লক্ষ্য ঠিক করুন আর অগ্রগতি দেখুন।\n\n"
            "<i>এই বট শুধু আসল (অর্গানিক) ভিউ ট্র্যাক করে। কখনও ভুয়া ভিউ তৈরি করে না।</i>\n\n"
            "নিচের অপশন থেকে বেছে নিন 👇"
        ),
        "main_menu": "🏠 <b>মূল মেনু</b>\nনিচের কিবোর্ড থেকে একটি অপশন বেছে নিন 👇",
        "help": (
            "ℹ️ <b>কীভাবে কাজ করে</b>\n\n"
            "1️⃣ <b>Reel যোগ করুন</b> চাপুন এবং আপনার পাবলিক Instagram Reel-এর লিংক পাঠান।\n"
            "2️⃣ ভিউ লক্ষ্য বেছে নিন (১K, ৫K, ১০K, ৫০K, ১০০K অথবা কাস্টম)।\n"
            "3️⃣ বট আপনার অগ্রগতি দেখাবে। Instagram পাবলিকলি ভিউ সংখ্যা না দিলে "
            "<b>ভিউ আপডেট</b> চেপে Instagram Insights-এর সংখ্যাটি লিখে দিন।\n\n"
            "🛡 <b>ন্যায্য ব্যবহার:</b> ReelView Bot শুধু আপনার Reel যে আসল ভিউ পায় তা <i>ট্র্যাক</i> করে। "
            "এটি ভিউ তৈরি করে না, ভিউয়ার অ্যাকাউন্ট ব্যবহার করে না, Instagram-এর নিরাপত্তাও এড়ায় না।\n\n"
            "<b>কমান্ড</b>\n"
            "/start — মূল মেনু\n"
            "/menu — মূল মেনু\n"
            "/cancel — চলমান কাজ বাতিল\n"
            "/help — এই সাহায্য"
        ),
        "ask_url": (
            "🔗 <b>আপনার Instagram Reel-এর লিংক পাঠান</b>\n\n"
            "উদাহরণ:\n<code>https://www.instagram.com/reel/ABC123xyz/</code>\n\n"
            "Reel-টি পাবলিক হতে হবে।"
        ),
        "invalid_url": (
            "❌ এটি সঠিক Instagram Reel লিংক মনে হচ্ছে না।\n\n"
            "এই ধরনের লিংক পাঠান:\n<code>https://www.instagram.com/reel/ABC123xyz/</code>\n\n"
            "টিপ: Instagram-এ ••• চেপে <b>Copy link</b> করুন।"
        ),
        "fetching": "⏳ আপনার Reel যাচাই করা হচ্ছে…",
        "fetching_short": "⏳ রিফ্রেশ হচ্ছে…",
        "reel_added": "✅ <b>Reel যোগ হয়েছে!</b>",
        "duplicate": "ℹ️ এই Reel আপনি আগেই যোগ করেছেন।",
        "limit_reached": "⚠️ আপনি সর্বোচ্চ <b>{limit}</b>টি Reel যোগ করেছেন। নতুন যোগ করতে একটি মুছুন।",
        "choose_target": "🎯 <b>আপনার ভিউ লক্ষ্য বেছে নিন:</b>",
        "ask_custom": (
            "✍️ আপনার কাস্টম লক্ষ্য সংখ্যায় লিখুন (যেমন <code>25000</code> বা <code>25k</code>)।\n\n"
            "অনুমোদিত সীমা: {min} – {max}।"
        ),
        "invalid_number": "❌ সঠিক সংখ্যা লিখুন, যেমন <code>1500</code> বা <code>1.5k</code>।",
        "out_of_range": "❌ সংখ্যাটি {min} থেকে {max}-এর মধ্যে হতে হবে।",
        "target_set": "🎯 লক্ষ্য সেভ হয়েছে: <b>{target}</b> ভিউ।",
        "reel_title_line": "📝 {title}\n",
        "reel_card": (
            "🎬 <b>Reel</b> <code>{code}</code>\n"
            "{title_line}"
            "🔗 {url}\n"
            "👤 লেখক: {author}\n\n"
            "👁 বর্তমান ভিউ: <b>{current}</b> {source}\n"
            "🎯 লক্ষ্য ভিউ: <b>{target}</b>\n"
            "📉 বাকি: <b>{remaining}</b>\n\n"
            "{bar} <b>{pct}%</b>\n"
            "📌 অবস্থা: {status}"
        ),
        "not_set": "ঠিক করা হয়নি",
        "unknown": "অজানা",
        "src_auto": "(স্বয়ংক্রিয়ভাবে পাওয়া)",
        "src_manual": "(আপনার দেওয়া)",
        "src_none": "(পাওয়া যায়নি)",
        "status_no_target": "⚪ লক্ষ্য ঠিক করা হয়নি",
        "status_pending": "⏳ চলমান",
        "status_completed": "✅ সম্পন্ন",
        "note_no_views": (
            "ℹ️ Instagram এই Reel-এর ভিউ সংখ্যা পাবলিকলি দেখায় না। "
            "<b>ভিউ আপডেট</b> চেপে Instagram Insights-এর সংখ্যাটি লিখে দিন।"
        ),
        "no_reels": "📭 আপনি এখনও কোনো Reel যোগ করেননি।",
        "reels_title": "📋 <b>আমার Reel</b> — পৃষ্ঠা {page}/{pages}\nবিস্তারিত দেখতে একটি Reel চাপুন।",
        "ask_views": (
            "✍️ Instagram Insights থেকে বর্তমান ভিউ সংখ্যাটি লিখুন "
            "(যেমন <code>1520</code> বা <code>1.5k</code>)।"
        ),
        "views_updated": "✅ ভিউ আপডেট হয়েছে।",
        "views_refreshed": "✅ পাবলিক পেজ থেকে ভিউ রিফ্রেশ হয়েছে।",
        "views_unavailable": (
            "ℹ️ Instagram এই মুহূর্তে এই Reel-এর ভিউ পাবলিকলি দেখাচ্ছে না। "
            "<b>ভিউ আপডেট</b> চেপে নিজে লিখে দিন।"
        ),
        "completed_congrats": "🎉 <b>অভিনন্দন!</b> আপনি লক্ষ্যে পৌঁছে গেছেন!",
        "deleted": "🗑 Reel মুছে ফেলা হয়েছে।",
        "confirm_delete": "⚠️ এই Reel তালিকা থেকে মুছে ফেলবেন? এটি ফেরানো যাবে না।",
        "not_found": "❌ Reel খুঁজে পাওয়া যায়নি।",
        "cooldown": "⏱ আবার রিফ্রেশ করতে {seconds} সেকেন্ড অপেক্ষা করুন।",
        "dashboard": (
            "📊 <b>আমার ড্যাশবোর্ড</b>\n\n"
            "🎬 জমা দেওয়া Reel: <b>{total}</b>\n"
            "✅ সম্পন্ন লক্ষ্য: <b>{completed}</b>\n"
            "⏳ চলমান লক্ষ্য: <b>{pending}</b>\n"
            "👁 মোট ট্র্যাক করা ভিউ: <b>{views}</b>\n\n"
            "🕒 সদস্য হয়েছেন: {joined}"
        ),
        "history_title": "🕘 <b>সাম্প্রতিক কার্যকলাপ</b>\n\n{items}",
        "history_empty": "এখনও কোনো কার্যকলাপ নেই।",
        "act_reel_added": "Reel যোগ করা হয়েছে",
        "act_target_set": "লক্ষ্য ঠিক করা হয়েছে",
        "act_views_updated": "ভিউ আপডেট",
        "act_reel_deleted": "Reel মুছে ফেলা হয়েছে",
        "act_lang_changed": "ভাষা পরিবর্তন",
        "banned": "🚫 এই বট ব্যবহারে আপনার অ্যাক্সেস সীমিত করা হয়েছে।",
        "maintenance": "🛠 বট এখন রক্ষণাবেক্ষণে আছে। একটু পরে আবার চেষ্টা করুন।",
        "error_generic": "⚠️ কিছু একটা সমস্যা হয়েছে। আবার চেষ্টা করুন।",
        "not_admin": "⛔ শুধু অ্যাডমিনদের জন্য।",
        "cancelled": "❎ বাতিল করা হয়েছে।",
        "hint_unknown": "🤔 বুঝতে পারিনি। নিচের মেনু ব্যবহার করুন, অথবা একটি Instagram Reel লিংক পাঠান।",
        # ---- admin
        "admin_panel": "🛠 <b>অ্যাডমিন প্যানেল</b>\n\nএকটি অংশ বেছে নিন:",
        "admin_stats": (
            "📈 <b>বটের পরিসংখ্যান</b>\n\n"
            "👥 মোট ইউজার: <b>{total_users}</b>\n"
            "🟢 সক্রিয় ইউজার (৭ দিন): <b>{active_users}</b>\n"
            "🆕 আজ নতুন: <b>{new_today}</b>\n"
            "🚫 ব্যান করা: <b>{banned_users}</b>\n\n"
            "🎬 জমা দেওয়া Reel: <b>{total_reels}</b>\n"
            "✅ সম্পন্ন: <b>{completed_reels}</b>\n"
            "⏳ চলমান: <b>{pending_reels}</b>\n"
            "⚡ আজকের কার্যকলাপ: <b>{activity_today}</b>"
        ),
        "admin_users_title": "👥 <b>ইউজার</b> — পৃষ্ঠা {page}/{pages}\nপরিচালনা করতে একজনকে চাপুন।",
        "admin_user": (
            "👤 <b>{name}</b>\n"
            "ID: <code>{uid}</code>\n"
            "ইউজারনেম: {username}\n"
            "ভাষা: {lang}\n"
            "যোগ দিয়েছেন: {joined}\n"
            "সর্বশেষ সক্রিয়: {last}\n"
            "Reel: <b>{reels}</b> (✅ {completed})\n"
            "অবস্থা: {status}"
        ),
        "user_active": "🟢 সক্রিয়",
        "user_banned": "🚫 ব্যান করা",
        "ban_done": "🚫 ইউজার <code>{uid}</code> ব্যান করা হয়েছে।",
        "unban_done": "✅ ইউজার <code>{uid}</code> আনব্যান করা হয়েছে।",
        "cannot_ban_admin": "⛔ অ্যাডমিনকে ব্যান করা যায় না।",
        "ask_user_id": "🔎 Telegram ইউজার ID পাঠান।",
        "user_not_found": "❌ ইউজার খুঁজে পাওয়া যায়নি।",
        "admin_settings": (
            "⚙️ <b>বটের সেটিংস</b>\n\n"
            "🛠 রক্ষণাবেক্ষণ মোড: <b>{maintenance}</b>\n"
            "🎬 প্রতি ইউজারে সর্বোচ্চ Reel: <b>{max_reels}</b>"
        ),
        "on": "চালু",
        "off": "বন্ধ",
        "ask_max_reels": "✍️ প্রতি ইউজারে সর্বোচ্চ কতটি Reel হবে তা লিখুন (১–৫০০)।",
        "setting_saved": "✅ সেটিং সেভ হয়েছে।",
        "ask_broadcast": (
            "📢 ঘোষণার লেখা পাঠান। এটি সব সক্রিয় ইউজারের কাছে সাধারণ টেক্সট হিসেবে যাবে।\n\n"
            "বাতিল করতে /cancel পাঠান।"
        ),
        "broadcast_preview": "📢 <b>প্রিভিউ</b>\n\n{text}\n\n— <b>{count}</b> জন ইউজারের কাছে যাবে। এখন পাঠাবেন?",
        "broadcast_started": "🚀 ব্রডকাস্ট শুরু হয়েছে… শেষ হলে জানিয়ে দেব।",
        "broadcast_done": "📢 <b>ব্রডকাস্ট শেষ</b>\n\n✅ পৌঁছেছে: <b>{ok}</b>\n❌ ব্যর্থ: <b>{fail}</b>",
        # ---- buttons
        "btn_add": "➕ Reel যোগ করুন",
        "btn_my_reels": "📋 আমার Reel",
        "btn_dashboard": "📊 ড্যাশবোর্ড",
        "btn_language": "🌐 ভাষা",
        "btn_help": "ℹ️ সাহায্য",
        "btn_admin": "🛠 অ্যাডমিন প্যানেল",
        "btn_back": "⬅️ পিছনে",
        "btn_home": "🏠 মূল মেনু",
        "btn_cancel": "❌ বাতিল",
        "btn_refresh": "🔄 রিফ্রেশ",
        "btn_set_views": "✍️ ভিউ আপডেট",
        "btn_change_target": "🎯 লক্ষ্য বদলান",
        "btn_delete": "🗑 মুছুন",
        "btn_confirm_delete": "✅ হ্যাঁ, মুছুন",
        "btn_history": "🕘 ইতিহাস",
        "btn_custom": "✍️ কাস্টম ভিউ",
        "btn_views": "{n} ভিউ",
        "btn_open": "🔗 Instagram-এ খুলুন",
        "btn_a_stats": "📈 পরিসংখ্যান",
        "btn_a_users": "👥 ইউজার",
        "btn_a_settings": "⚙️ সেটিংস",
        "btn_a_broadcast": "📢 ব্রডকাস্ট",
        "btn_a_find": "🔎 ইউজার খুঁজুন",
        "btn_ban": "🚫 ব্যান",
        "btn_unban": "✅ আনব্যান",
        "btn_maint": "🛠 রক্ষণাবেক্ষণ চালু/বন্ধ",
        "btn_maxreels": "🎬 সর্বোচ্চ Reel সেট",
        "btn_send": "🚀 এখনই পাঠান",
    },
}


def t(lang: str, key: str, **kwargs: object) -> str:
    """Translate `key` into `lang` (falls back to English, then to the key)."""
    table = TEXTS.get(lang) or TEXTS["en"]
    template = table.get(key) or TEXTS["en"].get(key) or key
    try:
        return template.format(**kwargs)
    except (KeyError, IndexError):
        return template
