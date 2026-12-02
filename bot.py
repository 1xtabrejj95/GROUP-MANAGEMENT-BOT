# -*- coding: utf-8 -*-
"""
Smart Group Management + Roast & Fun Bot
Single-file aiogram v3 bot (aiogram==3.13.1 + aiosqlite)
⚡ Made by @TGNOWAIZEN
"""
from __future__ import annotations

import asyncio
import html
import json
import logging
import random
import re
import time
from datetime import date, datetime, timedelta
from typing import Optional

import aiosqlite
from aiogram import BaseMiddleware, Bot, Dispatcher, F, Router
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.exceptions import TelegramAPIError, TelegramRetryAfter
from aiogram.filters import (
    ChatMemberUpdatedFilter,
    Command,
    CommandObject,
    CommandStart,
    JOIN_TRANSITION,
)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import (
    CallbackQuery,
    ChatMemberUpdated,
    ChatPermissions,
    ErrorEvent,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

# ============================================================
#                     CONFIGURATION (EDIT ME)
# ============================================================
BOT_TOKEN = "8318899209:AAHlAbCcqpfZKSSmljtN7TgLDdk66DhYdQA"
OWNER_ID = 8568099330                      # Main admin Telegram user ID
OWNER_USERNAME = "@TGNOWAIZEN"
FORCE_JOIN_CHANNEL = "-1003551671276"        # Channel @username or -100... ID ("" = disable)
UPI_ID = "tabrejfxyt@okhdfcbank"
VIP_PRICE_TEXT = "₹199 / Month"
FIRE_EFFECT_ID = "5104841245755180586"    # Used only in private chats, always wrapped in try/except

DB_PATH = "bot_data.db"
MAX_WARNS = 3
CAPTCHA_TIMEOUT = 60                      # seconds
XP_PER_MESSAGE = 5
XP_COOLDOWN_SECONDS = 15
MATH_WIN_XP = 50
VIP_DAYS_ON_APPROVE = 30
# ============================================================

logging.basicConfig(level=logging.INFO, format="%(asctime)s | %(levelname)s | %(message)s")
log = logging.getLogger("smartbot")

BRAND = f"⚡ Made by {OWNER_USERNAME}"
PROMO = f"⚡ Powered by {OWNER_USERNAME}"
TROLL = f"HAHAHA 😂😂 Ye button sirf {OWNER_USERNAME} ke liye hai!"
GROUPS = {"group", "supergroup"}

router = Router()
DB: aiosqlite.Connection = None  # type: ignore
BOT_USERNAME = ""
BOT_ID = 0

BG_TASKS: set = set()
ADMIN_CACHE: dict = {}
SEEN_CACHE: dict = {}
XP_COOLDOWN: dict = {}
THROTTLE: dict = {}
MATH_GAMES: dict = {}
PENDING_CAPTCHA: dict = {}
FILTER_CACHE: dict = {}
CUSTOM_BAD_CACHE: dict = {}
CHANNEL_URL_CACHE: dict = {}


# ============================================================
#                          DATA LISTS
# ============================================================
BUILTIN_BADWORDS = [
    "madarchod", "madarchod", "behenchod", "bhenchod", "bhosdike", "bhosdika", "bhosadi",
    "chutiya", "chutiye", "chutiyapa", "gandu", "gaandu", "gaand", "lund", "lauda", "laude",
    "randi", "raand", "harami", "haramkhor", "kamina", "bkl", "bsdk", "mkc", "bhosda",
    "fuck", "fucker", "fucking", "motherfucker", "shit", "bitch", "asshole", "bastard",
    "dick", "slut", "whore", "cunt",
]
BUILTIN_BAD_RE = re.compile(
    r"(?<!\w)(?:" + "|".join(re.escape(w) for w in sorted(set(BUILTIN_BADWORDS), key=len, reverse=True)) + r")(?!\w)",
    re.IGNORECASE,
)
LINK_RE = re.compile(r"(?:https?://|www\.|t\.me/|telegram\.me/|telegram\.dog/|wa\.me/)", re.IGNORECASE)
MENTION_RE = re.compile(r"(?<![\w.@])@[A-Za-z][A-Za-z0-9_]{4,31}\b")

ROASTS = [
    "{target}, teri shakal dekh ke toh mirror bhi bolta hai 'bhai thoda gap rakh' 🪞",
    "{target} itna slow hai ki loading screen bhi usse overtake kar leti hai 🐌",
    "{target} ka IQ room temperature se bhi kam hai, aur winter chal rahi hai 🥶",
    "{target} wo banda hai jo WiFi ka password puchne ke baad bhi 'connected' nahi hota 📶",
    "{target}, tere jokes itne purane hain ki unpe carbon dating lagani padegi 🦖",
    "{target} ka confidence dekho, phir uski marksheet dekho — dono ka koi rishta nahi 📉",
    "{target} itna lazy hai ki sapne mein bhi 'snooze' daba deta hai 😴",
    "{target} ke itne 'kal se gym jaunga' hain ki gym wale bhi usse chanda maangte hain 🏋️",
    "{target}, tu woh notification hai jo sab ignore kar dete hain 🔕",
    "{target} ki battery aur dimaag — dono 1% pe chalte hain 🔋",
    "{target} itna bakwaas karta hai ki spam folder bhi usse resign de gaya 📧",
    "{target}, tera attitude dekh ke lagta hai Ambani ko udhaar tune hi diya hai 💸",
    "{target} ki fashion sense dekh ke colour-blind log bhi bolte hain 'main toh dekh hi nahi sakta' 👕",
    "{target} woh insaan hai jo 'seen' karke bhi reply nahi karta aur online dikh ke bhi busy hai 👻",
    "{target} ka dimaag Windows XP jaisa hai — purana, slow aur har 5 min mein hang 🖥️",
    "{target}, tere plans itne strong hain ki 5 minute mein cancel ho jaate hain 📅",
    "{target} itna overacting karta hai ki Oscar wale usse waiting list mein daal chuke hain 🎭",
    "{target} ki cooking dekh ke Maggi bhi kehti hai 'main toh simple hi theek hoon' 🍜",
    "{target}, tu itna cringe hai ki cringe khud tujhse training leta hai 😬",
    "{target} ki hairstyle dekh ke lagta hai barber ne purana badla liya hai 💈",
    "{target} ka sense of humour 404 hai — Not Found 🚫",
    "{target}, tu itna bhaav khata hai ki sabzi mandi wale tujhe franchise dena chahte hain 🥦",
    "{target} ki selfie dekh ke front camera ne bhi 'back' kar liya 📸",
    "{target} woh banda hai jo exam se ek raat pehle puchta hai 'syllabus kya hai?' 📚",
    "{target}, teri baatein sunke Siri ne bhi bol diya 'I didn't catch that' 🎙️",
    "{target} itna tez hai ki apni hi chaal mein phas jaata hai ♟️",
    "{target} ka dimaag Chrome jaisa hai — 47 tabs open aur sab hang 🌐",
    "{target}, tu woh alarm hai jo bajta toh hai par koi uthta nahi ⏰",
    "{target} ke last 'good idea' ne poora group chat silent kar diya 🤫",
    "{target} itna filmy hai ki zindagi bhi bolti hai 'bhai script alag likh' 🎬",
    "{target}, tere paas itna gyaan hai ki Google bhi puchta hai 'Did you mean: shant ho ja?' 🔍",
    "{target} ki dosti hotspot jaisi hai — zaroorat ho tabhi connect hoti hai 📡",
    "{target} ne itni baar 'bas 5 min' bola hai ki ghadi ne apna time zone badal liya 🕰️",
    "{target}, tu woh pizza hai jis pe pineapple dala hai — sab confused, koi khush nahi 🍕",
    "{target} ka reply time itna slow hai ki carrier pigeon bhi jaldi pahunch jaata 🕊️",
    "{target} itna 'unique' hai ki original bhi usse copy karne se mana kar deta hai 🧬",
    "{target}, teri dance dekh ke lagta hai bijli ka jhatka laga hai ⚡💃",
    "{target} ke jokes sunke laughter track bhi 'skip' kar deta hai 😂",
    "{target} itna backbencher hai ki teri attendance sirf WiFi pe lagti hai 🪑",
    "{target}, teri singing itni deadly hai ki kutte bhi apna ringtone badal lete hain 🎤🐶",
    "{target} ki planning dekh ke Titanic ka captain bolega 'bhai, meri toh phir bhi theek thi' 🚢",
    "{target} itna paisa bachata hai ki apne saath bhi 'split bill' karta hai 💰",
    "{target}, tu woh error hai jo restart karne pe bhi nahi jaata 🔁",
    "{target} ka style itna alag hai ki trend bhi tujhe dekh ke raasta badal leta hai 🛣️",
    "{target}, tere 'main busy hoon' ka matlab hai 'main reels dekh raha hoon' 📱",
    "{target} ka dimaag aur Jio ka free recharge — dono limited period offer the ⏳",
    "{target} ki kismat aisi hai ki lottery bhi 'try again' bolti hai 🎰",
    "{target}, tu woh dost hai jo group photo mein sabse aage aakar bhi crop ho jaata hai ✂️",
    "{target} itna drama karta hai ki Ekta Kapoor ne tujhe consultant rakh liya hai 📺",
    "{target}, tera 'main sab sambhal lunga' ka matlab hai 'sab bigad jaayega' 🔥",
    "{target} ke phone mein itne apps hain par ek bhi kaam ka nahi — bilkul tere jaisa 📲",
    "{target} ki neend itni gehri hai ki bhookamp bhi alarm laga ke aaya tha 🌍",
    "{target}, tu Monday jaisa hai — koi pasand nahi karta, par tu aa hi jaata hai 📆",
    "{target} ka attitude Himalaya jitna ooncha aur aukaat Maggi ke packet jitni 🏔️",
    "{target} ka sapna IAS banna tha, par alarm ne sabse pehle usse resign kar diya 🎓",
    "{target}, teri aadatein 2G hain aur duniya 5G pe chal rahi hai 📶",
    "{target} itna formal hai ki 'hi' bhi 'Dear Sir/Madam' se shuru karta hai 🎩",
    "{target} ke paas itne bahane hain ki bahane wale bhi usse subscribe karte hain 🧳",
    "{target}, tu woh charger hai jo zaroorat ke time pe kabhi nahi milta 🔌",
    "{target} ka dimaag aur neend dono 'airplane mode' pe hain ✈️",
    "{target}, tu chai mein namak jaisa hai — koi expect nahi karta, kisi ko pachta nahi ☕",
    "{target} ki gaming dekh ke bots bhi bolte hain 'bhai tu mujhse bhi kharab hai' 🎮",
    "{target} itna overthink karta hai ki sochte sochte 'think' ki spelling bhool jaata hai 🤯",
    "{target}, tu woh tubelight hai jo late jalti hai par jab jalti hai toh sabko pata chalta hai 💡",
    "{target} ke paas 1 GB data hai aur 100 GB ke bahane 📉",
    "{target}, tu itna 'chill' hai ki fridge bhi tujhse jealous hai 🧊",
]

AURA_TIERS = [
    (9000, [
        "🌟 GOD-TIER AURA! Tujhe dekh ke Sun bhi sunglasses pehen leta hai 😎",
        "👑 Legendary! Teri entry pe background music khud bajne lagta hai 🎶",
        "🔥 Bhai tu walking main-character hai, baaki sab extras 🎬",
    ]),
    (5000, [
        "💪 Mast aura hai! Log tujhe dekh ke bina wajah seedhe ho jaate hain",
        "😎 Solid vibes! Teri presence pe WiFi ki speed bhi badh jaati hai",
        "✨ Respect +1! Tu group ka certified swag-master hai",
    ]),
    (1000, [
        "🙂 Theek-thaak aura hai, thoda aur grind kar bhai",
        "👍 Chalega! Na zyada hot, na zyada cold — bilkul chai jaisa ☕",
        "😌 Decent aura, par main-character banne mein abhi time hai",
    ]),
    (0, [
        "😐 Aura toh hai, bas kaam ke time pe load nahi hota",
        "🫥 Tera aura 'seen' pe pade hue message jaisa hai",
        "🤏 Itna kam aura? Thoda confidence download kar le",
    ]),
    (-5000, [
        "💀 Negative aura! Tere aate hi mehfil mein silence ho jaata hai",
        "📉 Aura crash! Stock market bhi tujhse behtar perform kar raha hai",
        "🥶 Bhai tera aura minus mein hai, AC band kar do, tu hi kaafi hai",
    ]),
    (-10000, [
        "☠️ AURA BANKRUPT! Tere aura pe toh NPA lag chuka hai",
        "🕳️ Black hole hai tu — sabka aura kheench ke gayab kar deta hai",
        "🚨 Emergency! Aura ambulance bulao, case serious hai",
    ]),
]

SHIP_VERDICTS = [
    (90, "💍 Made for each other! Shaadi ka card chhapwa lo!"),
    (70, "😍 Bahut strong jodi! Bas ab proposal ki der hai."),
    (50, "🙂 Achha match hai, thoda effort lagao toh set hai."),
    (30, "😬 Dost bane raho, wahi safe hai."),
    (10, "💀 Chemistry itni kam hai ki lab wale bhi hans rahe hain."),
    (0, "🧊 Zero chemistry! Ye toh Doordarshan aur Netflix ka match hai."),
]

IQ_REMARKS = [
    (160, "🧠 Einstein bhi tujhse tuition lega!"),
    (120, "🤓 Genius level! Bas WiFi ka password yaad rakhna seekh le."),
    (90, "🙂 Normal insaan — na zyada tez, na zyada slow."),
    (60, "😅 Dimaag hai, bas 'power saving mode' pe chal raha hai."),
    (40, "🪫 Battery 5% — kripya charger lagayein."),
    (0, "🥔 Aloo bhi tujhse competition mein aage nikal gaya!"),
]

LUCK_REMARKS = [
    (90, "🍀 Aaj lottery khareed le, kismat tere ghar chai peene aayi hai!"),
    (70, "😎 Aaj ka din tera hai, jo chahe try kar!"),
    (50, "🙂 Normal din hai, na zyada acha na bura."),
    (30, "😬 Aaj road cross karte time dhyan rakhna."),
    (10, "💀 Aaj ghar se mat nikal, kismat ne leave le rakhi hai."),
    (0, "🌑 Aaj toh chai bhi gir jaayegi, Maggi bhi jal jaayegi!"),
]

MATH_TEMPLATES = ("add_mul", "mul_sub", "paren_mul")

DEFAULT_WELCOME = "👋 Welcome {mention} to <b>{group}</b>!\n\nRules follow karo, maze karo aur /help se commands dekho 😎"

HELP_FUN = (
    "🎭 <b>Fun Commands</b>\n"
    "/roast — reply/tag karke roast karo 🔥\n"
    "/aura — daily aura score ✨\n"
    "/ship — love meter 💘 (reply ya 2 users tag karo)\n"
    "/iq — random IQ test 🧠\n"
    "/luck — aaj ki kismat 🍀\n"
    "/rank — apna level &amp; XP 🏅\n"
    "/top — Top 10 chatters 🏆\n"
    "/math — math battle, jeet ke +50 XP 🧮"
)
HELP_ADMIN = (
    "🛡️ <b>Admin Commands</b> (group admins only)\n"
    "/settings — toggle panel\n"
    "/warn /unwarn — warnings (3 = 1h mute)\n"
    "/ban /unban /mute [minutes] /unmute\n"
    "/pin — reply karke pin\n"
    "/purge — reply se current tak delete\n"
    "/filter &lt;keyword&gt; &lt;reply&gt; · /stopfilter &lt;keyword&gt; · /filters\n"
    "/setwelcome &lt;text&gt; — {mention} {name} {group}\n"
    "/addbadword &lt;word&gt; · /delbadword &lt;word&gt;\n"
    "/vip — VIP status · /id — chat ID"
)


# ============================================================
#                      SMALL HELPERS
# ============================================================
esc = html.escape


def mention(uid: int, name: str) -> str:
    return f'<a href="tg://user?id={uid}">{esc(name or "User")}</a>'


def now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def bar(pct: int) -> str:
    pct = max(0, min(100, int(pct)))
    filled = pct // 10
    return "█" * filled + "░" * (10 - filled) + f" {pct}%"


def kb(rows) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=rows)


def btn(text: str, data: str = None, url: str = None) -> InlineKeyboardButton:
    if url:
        return InlineKeyboardButton(text=text, url=url)
    return InlineKeyboardButton(text=text, callback_data=data)


def add_me_btn() -> InlineKeyboardButton:
    return btn("➕ Add Me To Your Group", url=f"https://t.me/{BOT_USERNAME}?startgroup=true")


def spawn(coro):
    task = asyncio.create_task(coro)
    BG_TASKS.add(task)
    task.add_done_callback(BG_TASKS.discard)
    return task


async def _delete_later(msg: Message, delay: float):
    await asyncio.sleep(delay)
    try:
        await msg.delete()
    except TelegramAPIError:
        pass


def delete_later(msg: Optional[Message], delay: float = 8):
    if msg:
        spawn(_delete_later(msg, delay))


async def safe_delete(message: Message) -> bool:
    try:
        await message.delete()
        return True
    except TelegramAPIError:
        return False


def throttled(user_id: int, secs: float = 3.0) -> bool:
    now = time.time()
    if now - THROTTLE.get(user_id, 0) < secs:
        return True
    THROTTLE[user_id] = now
    if len(THROTTLE) > 20000:
        THROTTLE.clear()
    return False


def level_title(level: int) -> str:
    if level >= 10:
        return "Legend 👑"
    if level >= 5:
        return "Group Ka Sher 🦁"
    if level >= 3:
        return "Chota Don 😎"
    return "Noob 🐣"


def pick_tier(tiers, value):
    for threshold, payload in tiers:
        if value >= threshold:
            return payload
    return tiers[-1][1]


# ============================================================
#                         DATABASE
# ============================================================
async def init_db():
    global DB
    DB = await aiosqlite.connect(DB_PATH)
    DB.row_factory = aiosqlite.Row
    await DB.execute("PRAGMA journal_mode=WAL")
    await DB.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY, username TEXT, full_name TEXT, joined_at TEXT
        );
        CREATE TABLE IF NOT EXISTS "groups" (
            chat_id INTEGER PRIMARY KEY, title TEXT,
            welcome_enabled INTEGER DEFAULT 1, welcome_text TEXT,
            antilink_enabled INTEGER DEFAULT 1, antibadword_enabled INTEGER DEFAULT 1,
            captcha_enabled INTEGER DEFAULT 1, night_mode INTEGER DEFAULT 0,
            is_vip INTEGER DEFAULT 0, vip_expiry TEXT, custom_badwords TEXT
        );
        CREATE TABLE IF NOT EXISTS warns (
            chat_id INTEGER, user_id INTEGER, count INTEGER DEFAULT 0,
            PRIMARY KEY (chat_id, user_id)
        );
        CREATE TABLE IF NOT EXISTS user_xp (
            chat_id INTEGER, user_id INTEGER, full_name TEXT,
            xp INTEGER DEFAULT 0, level INTEGER DEFAULT 1,
            PRIMARY KEY (chat_id, user_id)
        );
        CREATE TABLE IF NOT EXISTS filters (
            chat_id INTEGER, keyword TEXT, reply_text TEXT,
            PRIMARY KEY (chat_id, keyword)
        );
        CREATE TABLE IF NOT EXISTS seen (
            user_id INTEGER PRIMARY KEY, username TEXT, full_name TEXT
        );
        CREATE INDEX IF NOT EXISTS idx_seen_username ON seen(username);
        """
    )
    await DB.commit()


async def db_one(query: str, args=()):
    async with DB.execute(query, args) as cur:
        return await cur.fetchone()


async def db_all(query: str, args=()):
    async with DB.execute(query, args) as cur:
        return await cur.fetchall()


async def db_exec(query: str, args=()):
    await DB.execute(query, args)
    await DB.commit()


async def get_group(chat_id: int, title: str = None) -> dict:
    row = await db_one('SELECT * FROM "groups" WHERE chat_id=?', (chat_id,))
    if row is None:
        await db_exec('INSERT OR IGNORE INTO "groups"(chat_id, title) VALUES(?, ?)', (chat_id, title or "Unknown"))
        row = await db_one('SELECT * FROM "groups" WHERE chat_id=?', (chat_id,))
    return dict(row)


async def is_vip(chat_id: int) -> bool:
    if chat_id > 0:
        return False
    row = await db_one('SELECT is_vip, vip_expiry FROM "groups" WHERE chat_id=?', (chat_id,))
    if not row or not row["is_vip"]:
        return False
    if row["vip_expiry"]:
        try:
            if datetime.fromisoformat(row["vip_expiry"]) < datetime.now():
                await db_exec('UPDATE "groups" SET is_vip=0 WHERE chat_id=?', (chat_id,))
                return False
        except ValueError:
            pass
    return True


async def set_vip(chat_id: int, days: int) -> datetime:
    await get_group(chat_id)
    row = await db_one('SELECT is_vip, vip_expiry FROM "groups" WHERE chat_id=?', (chat_id,))
    base = datetime.now()
    if row["is_vip"] and row["vip_expiry"]:
        try:
            base = max(base, datetime.fromisoformat(row["vip_expiry"]))
        except ValueError:
            pass
    expiry = base + timedelta(days=days)
    await db_exec(
        'UPDATE "groups" SET is_vip=1, vip_expiry=? WHERE chat_id=?',
        (expiry.isoformat(timespec="seconds"), chat_id),
    )
    return expiry


async def get_stats():
    users = (await db_one("SELECT COUNT(*) FROM users"))[0]
    groups = (await db_one('SELECT COUNT(*) FROM "groups"'))[0]
    vips = (await db_one(
        'SELECT COUNT(*) FROM "groups" WHERE is_vip=1 AND (vip_expiry IS NULL OR vip_expiry > ?)',
        (now_iso(),),
    ))[0]
    return users, groups, vips


async def upsert_user(u):
    await db_exec(
        "INSERT INTO users(user_id, username, full_name, joined_at) VALUES(?,?,?,?) "
        "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, full_name=excluded.full_name",
        (u.id, u.username, u.full_name, now_iso()),
    )
    await remember_user(u)


async def remember_user(u):
    if not u.username:
        return
    uname = u.username.lower()
    if SEEN_CACHE.get(u.id) == uname:
        return
    SEEN_CACHE[u.id] = uname
    await db_exec(
        "INSERT INTO seen(user_id, username, full_name) VALUES(?,?,?) "
        "ON CONFLICT(user_id) DO UPDATE SET username=excluded.username, full_name=excluded.full_name",
        (u.id, uname, u.full_name),
    )


async def add_warn(chat_id: int, user_id: int, delta: int) -> int:
    row = await db_one("SELECT count FROM warns WHERE chat_id=? AND user_id=?", (chat_id, user_id))
    count = max(0, (row["count"] if row else 0) + delta)
    await db_exec(
        "INSERT INTO warns(chat_id, user_id, count) VALUES(?,?,?) "
        "ON CONFLICT(chat_id, user_id) DO UPDATE SET count=excluded.count",
        (chat_id, user_id, count),
    )
    return count


async def add_xp(chat_id: int, user_id: int, name: str, amount: int):
    row = await db_one("SELECT xp, level FROM user_xp WHERE chat_id=? AND user_id=?", (chat_id, user_id))
    xp, level = (row["xp"], row["level"]) if row else (0, 1)
    old_level = level
    xp += amount
    while xp >= 50 * level * (level + 1):  # cumulative: level L needs 100*L more XP
        level += 1
    await db_exec(
        "INSERT INTO user_xp(chat_id, user_id, full_name, xp, level) VALUES(?,?,?,?,?) "
        "ON CONFLICT(chat_id, user_id) DO UPDATE SET full_name=excluded.full_name, xp=excluded.xp, level=excluded.level",
        (chat_id, user_id, name, xp, level),
    )
    return xp, level, level > old_level


async def get_filters(chat_id: int) -> dict:
    if chat_id not in FILTER_CACHE:
        rows = await db_all("SELECT keyword, reply_text FROM filters WHERE chat_id=?", (chat_id,))
        FILTER_CACHE[chat_id] = {r["keyword"]: r["reply_text"] for r in rows}
    return FILTER_CACHE[chat_id]


# ============================================================
#                  ADMIN / TARGET HELPERS
# ============================================================
async def is_admin(bot: Bot, chat_id: int, user_id: int) -> bool:
    key = (chat_id, user_id)
    hit = ADMIN_CACHE.get(key)
    now = time.time()
    if hit and hit[0] > now:
        return hit[1]
    try:
        member = await bot.get_chat_member(chat_id, user_id)
        result = member.status in ("creator", "administrator")
    except TelegramAPIError:
        result = False
    if len(ADMIN_CACHE) > 5000:
        ADMIN_CACHE.clear()
    ADMIN_CACHE[key] = (now + 30, result)
    return result


async def is_admin_msg(message: Message) -> bool:
    if message.sender_chat and message.sender_chat.id == message.chat.id:
        return True  # anonymous admin
    u = message.from_user
    if not u:
        return False
    if u.id == OWNER_ID:
        return True
    return await is_admin(message.bot, message.chat.id, u.id)


async def extract_targets(message: Message) -> list:
    out: list = []
    keys: set = set()

    def push(d: dict):
        key = d["id"] or d["name"].lower()
        if key not in keys:
            keys.add(key)
            out.append(d)

    r = message.reply_to_message
    if r and r.from_user:
        u = r.from_user
        push({"id": u.id, "name": u.full_name, "html": mention(u.id, u.full_name)})
    text = message.text or message.caption or ""
    for ent in (message.entities or message.caption_entities or []):
        if ent.type == "text_mention" and ent.user:
            u = ent.user
            push({"id": u.id, "name": u.full_name, "html": mention(u.id, u.full_name)})
        elif ent.type == "mention":
            uname = ent.extract_from(text).lstrip("@")
            row = await db_one("SELECT user_id, full_name FROM seen WHERE username=?", (uname.lower(),))
            if row:
                nm = row["full_name"] or uname
                push({"id": row["user_id"], "name": nm, "html": mention(row["user_id"], nm)})
            else:
                push({"id": None, "name": "@" + uname, "html": "@" + esc(uname)})
    return out


async def mod_prepare(message: Message) -> Optional[dict]:
    if not await is_admin_msg(message):
        await message.reply("🚫 Ye command sirf group admins ke liye hai!")
        return None
    targets = await extract_targets(message)
    t = targets[0] if targets else None
    if not t or not t["id"]:
        await message.reply("↩️ User ke message pe reply karo (ya aisa user tag karo jise maine dekha ho).")
        return None
    if t["id"] == BOT_ID:
        await message.reply("😏 Mujhe mat chhedo, main admin ka bhi baap hoon!")
        return None
    if t["id"] == OWNER_ID or await is_admin(message.bot, message.chat.id, t["id"]):
        await message.reply("🛡️ Admins pe action nahi ho sakta!")
        return None
    return t


async def unrestrict(bot: Bot, chat_id: int, user_id: int):
    perms = None
    try:
        chat = await bot.get_chat(chat_id)
        perms = chat.permissions
    except TelegramAPIError:
        pass
    if perms is None:
        perms = ChatPermissions(
            can_send_messages=True, can_send_audios=True, can_send_documents=True,
            can_send_photos=True, can_send_videos=True, can_send_video_notes=True,
            can_send_voice_notes=True, can_send_polls=True, can_send_other_messages=True,
            can_add_web_page_previews=True, can_invite_users=True,
        )
    await bot.restrict_chat_member(chat_id, user_id, permissions=perms)


# ============================================================
#                  SENDING HELPERS (EFFECTS / FUN)
# ============================================================
async def send_fx(bot: Bot, chat_id: int, text: str, reply_markup=None):
    """Send with fire effect in private chats; silently falls back if unsupported."""
    if chat_id > 0 and FIRE_EFFECT_ID:
        try:
            return await bot.send_message(chat_id, text, reply_markup=reply_markup, message_effect_id=FIRE_EFFECT_ID)
        except Exception as e:
            log.warning("Effect not sent (%s), falling back", e)
    return await bot.send_message(chat_id, text, reply_markup=reply_markup)


async def fun_reply(message: Message, text: str, effect: bool = False):
    footer = "" if await is_vip(message.chat.id) else f"\n\n<i>{PROMO}</i>"
    markup = kb([[add_me_btn()]])
    full = text + footer
    if effect and message.chat.type == "private" and FIRE_EFFECT_ID:
        try:
            return await message.bot.send_message(
                message.chat.id, full, reply_markup=markup, message_effect_id=FIRE_EFFECT_ID
            )
        except Exception as e:
            log.warning("Effect not sent (%s), falling back", e)
    return await message.reply(full, reply_markup=markup)


async def safe_reply(message: Message, text: str, **kw):
    try:
        return await message.reply(text, **kw)
    except TelegramAPIError:
        return await message.reply(text, parse_mode=None, **kw)


async def edit(cb: CallbackQuery, text: str, markup=None):
    try:
        await cb.message.edit_text(text, reply_markup=markup)
    except (TelegramAPIError, AttributeError):
        pass


# ============================================================
#                  FORCE JOIN / MENUS (PRIVATE)
# ============================================================
class PayFlow(StatesGroup):
    group_id = State()
    screenshot = State()


class BroadcastState(StatesGroup):
    content = State()


async def force_join_ok(bot: Bot, user_id: int) -> bool:
    if not FORCE_JOIN_CHANNEL or user_id == OWNER_ID:
        return True
    try:
        m = await bot.get_chat_member(FORCE_JOIN_CHANNEL, user_id)
    except TelegramAPIError as e:
        log.warning("Force-join check failed (%s). Is the bot admin in the channel?", e)
        return True
    if m.status in ("left", "kicked"):
        return False
    if m.status == "restricted" and not getattr(m, "is_member", True):
        return False
    return True


async def channel_url(bot: Bot) -> str:
    ch = str(FORCE_JOIN_CHANNEL)
    if ch.startswith("@"):
        return f"https://t.me/{ch[1:]}"
    if ch in CHANNEL_URL_CACHE:
        return CHANNEL_URL_CACHE[ch]
    url = f"https://t.me/{OWNER_USERNAME.lstrip('@')}"
    try:
        c = await bot.get_chat(ch)
        if c.username:
            url = f"https://t.me/{c.username}"
        elif c.invite_link:
            url = c.invite_link
    except TelegramAPIError:
        pass
    CHANNEL_URL_CACHE[ch] = url
    return url


JOIN_TEXT = "🔒 <b>Access Locked!</b>\n\nBot use karne ke liye pehle hamara channel join karo, phir <b>Verify</b> dabao 👇"


async def join_kb(bot: Bot) -> InlineKeyboardMarkup:
    return kb([
        [btn("📢 Join Channel", url=await channel_url(bot))],
        [btn("✅ Verify Joined", "verify_join")],
    ])


def main_menu_kb(is_owner: bool) -> InlineKeyboardMarkup:
    rows = [
        [add_me_btn()],
        [btn("🔥 Fun Commands", "menu:fun"), btn("🛡️ Admin Commands", "menu:admin")],
        [btn("💎 Upgrade Group to VIP", "menu:vip")],
    ]
    if is_owner:
        rows.append([btn("👑 Owner Panel", "menu:owner")])
    return kb(rows)


async def start_text(user) -> str:
    users, groups, vips = await get_stats()
    return (
        f"🔥 <b>Welcome {esc(user.full_name)}!</b>\n\n"
        "Main hoon <b>Smart Group Manager + Roast Bot</b> — group ko safe rakhta hoon aur maze bhi deta hoon! 😎\n\n"
        "🛡️ Anti-Link • Anti-Badword • Captcha • Night Mode\n"
        "🎭 Roast • Aura • Ship • IQ • Luck\n"
        "🏆 XP Levels • Leaderboard • Math Game\n\n"
        "📊 <b>Live Stats</b>\n"
        f"👤 Users: <b>{users}</b>\n"
        f"👥 Groups: <b>{groups}</b>\n"
        f"💎 VIP Groups: <b>{vips}</b>\n\n"
        f"{BRAND}"
    )


async def send_main_menu(bot: Bot, chat_id: int, user):
    await send_fx(bot, chat_id, await start_text(user), main_menu_kb(user.id == OWNER_ID))


def vip_text() -> str:
    return (
        "💎 <b>Upgrade Your Group to VIP</b>\n\n"
        f"💰 Price: <b>{esc(VIP_PRICE_TEXT)}</b>\n"
        f"🏦 UPI ID: <code>{esc(UPI_ID)}</code>\n\n"
        "✨ <b>VIP Perks</b>\n"
        f"• Koi bhi '{esc(OWNER_USERNAME)}' promo footer nahi aayega\n"
        "• 💎 VIP status badge (/vip)\n"
        "• ⚡ Owner se priority support\n\n"
        "<b>Steps:</b>\n"
        "1️⃣ Upar UPI pe payment karo\n"
        "2️⃣ Neeche button dabao, Group ID bhejo\n"
        "3️⃣ Payment screenshot bhejo — approve hote hi VIP active! 🚀\n\n"
        f"{BRAND}"
    )


async def owner_text() -> str:
    users, groups, vips = await get_stats()
    return (
        "👑 <b>Owner Panel</b>\n\n"
        f"👤 Total Users: <b>{users}</b>\n"
        f"👥 Total Groups: <b>{groups}</b>\n"
        f"💎 VIP Groups: <b>{vips}</b>\n\n"
        "<b>Commands</b>\n"
        "/addvip &lt;group_id&gt; &lt;days&gt;\n"
        "/delvip &lt;group_id&gt;\n"
        "/id — group ID dekhne ke liye group mein use karo"
    )


def owner_kb() -> InlineKeyboardMarkup:
    return kb([
        [btn("📢 Broadcast", "own:bc"), btn("🔄 Refresh", "menu:owner")],
        [btn("🏠 Back", "menu:home")],
    ])


BACK_KB = kb([[btn("🏠 Back", "menu:home")]])


@router.message(CommandStart(), F.chat.type == "private")
async def cmd_start(message: Message, state: FSMContext, bot: Bot):
    await state.clear()
    await upsert_user(message.from_user)
    if not await force_join_ok(bot, message.from_user.id):
        await message.answer(JOIN_TEXT, reply_markup=await join_kb(bot))
        return
    await send_main_menu(bot, message.chat.id, message.from_user)


@router.message(CommandStart(), F.chat.type.in_(GROUPS))
async def cmd_start_group(message: Message):
    await message.reply(
        "⚡ Main zinda hoon! /help se saare commands dekho.\n\n" + BRAND,
        reply_markup=kb([[btn("💬 Open in DM", url=f"https://t.me/{BOT_USERNAME}?start=hi")]]),
    )


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(
        f"📖 <b>Help Menu</b>\n\n{HELP_FUN}\n\n{HELP_ADMIN}\n\n{BRAND}",
        reply_markup=kb([[add_me_btn()]]),
    )


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("❌ Cancelled.")


@router.message(Command("id"))
async def cmd_id(message: Message):
    uid = message.from_user.id if message.from_user else 0
    await message.reply(f"🆔 Chat ID: <code>{message.chat.id}</code>\n👤 Your ID: <code>{uid}</code>")


@router.callback_query(F.data == "verify_join")
async def cb_verify(cb: CallbackQuery, bot: Bot):
    if await force_join_ok(bot, cb.from_user.id):
        await cb.answer("✅ Verified!")
        try:
            await cb.message.delete()
        except (TelegramAPIError, AttributeError):
            pass
        await upsert_user(cb.from_user)
        await send_main_menu(bot, cb.from_user.id, cb.from_user)
    else:
        await cb.answer("❌ Pehle channel join karo, phir verify dabao!", show_alert=True)


@router.callback_query(F.data.startswith("menu:"))
async def cb_menu(cb: CallbackQuery, bot: Bot):
    page = cb.data.split(":", 1)[1]
    uid = cb.from_user.id
    if page == "owner" and uid != OWNER_ID:
        await cb.answer(TROLL, show_alert=True)
        return
    if not await force_join_ok(bot, uid):
        await edit(cb, JOIN_TEXT, await join_kb(bot))
        await cb.answer()
        return
    await cb.answer()
    if page == "home":
        await edit(cb, await start_text(cb.from_user), main_menu_kb(uid == OWNER_ID))
    elif page == "fun":
        await edit(cb, HELP_FUN + f"\n\n{BRAND}", BACK_KB)
    elif page == "admin":
        await edit(cb, HELP_ADMIN + f"\n\n{BRAND}", BACK_KB)
    elif page == "vip":
        await edit(cb, vip_text(), kb([[btn("📸 Send Payment Screenshot", "vip:pay")], [btn("🏠 Back", "menu:home")]]))
    elif page == "owner":
        await edit(cb, await owner_text(), owner_kb())


@router.message(Command("admin"))
async def cmd_admin(message: Message):
    if not message.from_user or message.from_user.id != OWNER_ID:
        await message.reply(TROLL)
        return
    if message.chat.type != "private":
        await message.reply("🔒 Owner panel ke liye mujhe DM karo.")
        return
    await message.answer(await owner_text(), reply_markup=owner_kb())


# ---------------------- VIP payment flow -----------------------
@router.callback_query(F.data == "vip:pay")
async def cb_vip_pay(cb: CallbackQuery, state: FSMContext, bot: Bot):
    if not await force_join_ok(bot, cb.from_user.id):
        await cb.answer("Pehle channel join karo!", show_alert=True)
        return
    await state.set_state(PayFlow.group_id)
    await cb.answer()
    await bot.send_message(
        cb.from_user.id,
        "🆔 <b>Step 1/2</b>\n\nApne group ka <b>Group ID</b> bhejo (jaise <code>-1001234567890</code>).\n"
        "💡 Group mein mujhe add karke <code>/id</code> likho — ID mil jaayegi.\n\n/cancel se wapas.",
    )


@router.message(PayFlow.group_id, F.chat.type == "private", F.text, ~F.text.startswith("/"))
async def pay_group_id(message: Message, state: FSMContext, bot: Bot):
    txt = message.text.strip()
    if not re.fullmatch(r"-\d{5,20}", txt):
        await message.answer("❌ Galat ID! Group ID negative number hoti hai, jaise <code>-1001234567890</code>.")
        return
    gid = int(txt)
    try:
        chat = await bot.get_chat(gid)
        member = await bot.get_chat_member(gid, message.from_user.id)
    except TelegramAPIError:
        await message.answer("❌ Mujhe ye group nahi mila. Pehle mujhe group mein add karo, phir ID bhejo.")
        return
    if member.status not in ("creator", "administrator") and message.from_user.id != OWNER_ID:
        await message.answer("🚫 Aap us group ke admin nahi ho.")
        return
    await state.update_data(gid=gid, gtitle=chat.title or str(gid))
    await state.set_state(PayFlow.screenshot)
    await message.answer(
        f"✅ Group: <b>{esc(chat.title or str(gid))}</b>\n\n📸 <b>Step 2/2</b> — ab payment ka screenshot (photo) bhejo."
    )


@router.message(PayFlow.screenshot, F.chat.type == "private", F.photo | F.document)
async def pay_screenshot(message: Message, state: FSMContext, bot: Bot):
    data = await state.get_data()
    gid = data.get("gid")
    u = message.from_user
    caption = (
        "💎 <b>New VIP Payment Request</b>\n\n"
        f"👤 User: {mention(u.id, u.full_name)} (<code>{u.id}</code>)\n"
        f"🔗 Username: {('@' + esc(u.username)) if u.username else 'N/A'}\n"
        f"👥 Group: <b>{esc(data.get('gtitle', ''))}</b>\n"
        f"🆔 Group ID: <code>{gid}</code>\n"
        f"💰 Price: {esc(VIP_PRICE_TEXT)}"
    )
    markup = kb([[
        btn(f"✅ Approve ({VIP_DAYS_ON_APPROVE}d)", f"pay_ok:{gid}:{u.id}"),
        btn("❌ Reject", f"pay_no:{gid}:{u.id}"),
    ]])
    try:
        if message.photo:
            await bot.send_photo(OWNER_ID, message.photo[-1].file_id, caption=caption, reply_markup=markup)
        else:
            await bot.send_document(OWNER_ID, message.document.file_id, caption=caption, reply_markup=markup)
    except TelegramAPIError as e:
        log.error("Could not forward payment to owner: %s", e)
        await message.answer("❌ Owner tak nahi pahunch paya. Thodi der baad try karo.")
        return
    await state.clear()
    await message.answer("✅ Screenshot owner ko bhej diya! Approval ke baad aapko message aayega. 🙏")


@router.message(PayFlow.screenshot, F.chat.type == "private")
async def pay_screenshot_invalid(message: Message):
    await message.answer("📸 Kripya payment ka <b>screenshot (photo)</b> bhejo. /cancel se wapas.")


@router.callback_query(F.data.startswith(("pay_ok:", "pay_no:")))
async def cb_pay_decision(cb: CallbackQuery, bot: Bot):
    if cb.from_user.id != OWNER_ID:
        await cb.answer(TROLL, show_alert=True)
        return
    action, gid_s, uid_s = cb.data.split(":")
    gid, uid = int(gid_s), int(uid_s)
    if action == "pay_ok":
        expiry = await set_vip(gid, VIP_DAYS_ON_APPROVE)
        status = f"✅ <b>APPROVED</b> — VIP till {expiry:%d %b %Y}"
        try:
            await send_fx(
                bot, uid,
                f"🎉 <b>Payment Approved!</b>\n\nAapka group <code>{gid}</code> ab 💎 VIP hai — {expiry:%d %b %Y} tak!\n\n{BRAND}",
            )
        except TelegramAPIError:
            pass
        try:
            await bot.send_message(gid, "💎 <b>This group is now VIP!</b> Promo footers hata diye gaye hain. Enjoy! 🚀")
        except TelegramAPIError:
            pass
    else:
        status = "❌ <b>REJECTED</b>"
        try:
            await bot.send_message(
                uid, f"❌ Aapka payment request reject ho gaya. Help ke liye {esc(OWNER_USERNAME)} se contact karo."
            )
        except TelegramAPIError:
            pass
    try:
        await cb.message.edit_caption(caption=(cb.message.html_text or "") + f"\n\n{status}", reply_markup=None)
    except (TelegramAPIError, AttributeError):
        pass
    await cb.answer("Done!")


# -------------------------- Owner ------------------------------
@router.callback_query(F.data == "own:bc")
async def cb_broadcast_start(cb: CallbackQuery, state: FSMContext, bot: Bot):
    if cb.from_user.id != OWNER_ID:
        await cb.answer(TROLL, show_alert=True)
        return
    await state.set_state(BroadcastState.content)
    await cb.answer()
    await bot.send_message(
        OWNER_ID,
        "📢 <b>Broadcast Mode</b>\n\nAb woh message bhejo (text / photo / video / forward — kuch bhi) jo sabko bhejna hai.\n"
        "/cancel se abort.",
    )


@router.message(BroadcastState.content, F.chat.type == "private", F.from_user.id == OWNER_ID)
async def bc_receive(message: Message, state: FSMContext, bot: Bot):
    await state.clear()
    status = await message.answer("📢 Broadcast shuru ho raha hai...")
    spawn(run_broadcast(bot, message.chat.id, message.message_id, status))


async def run_broadcast(bot: Bot, src_chat: int, src_msg: int, status: Message):
    users = [r[0] for r in await db_all("SELECT user_id FROM users")]
    groups = [r[0] for r in await db_all('SELECT chat_id FROM "groups"')]
    targets = list(dict.fromkeys(users + groups))
    total, ok, fail = len(targets), 0, 0
    for i, cid in enumerate(targets, 1):
        try:
            await bot.copy_message(cid, src_chat, src_msg)
            ok += 1
        except TelegramRetryAfter as e:
            await asyncio.sleep(e.retry_after + 1)
            try:
                await bot.copy_message(cid, src_chat, src_msg)
                ok += 1
            except TelegramAPIError:
                fail += 1
        except TelegramAPIError:
            fail += 1
        if i % 20 == 0 or i == total:
            try:
                await status.edit_text(
                    f"📢 <b>Broadcasting...</b>\n{bar(int(i * 100 / total))}\n"
                    f"✅ Sent: {ok}  ❌ Failed: {fail}  📦 {i}/{total}"
                )
            except TelegramAPIError:
                pass
        await asyncio.sleep(0.05)
    try:
        await status.edit_text(
            f"✅ <b>Broadcast Complete!</b>\n\n📦 Total: {total}\n✅ Sent: {ok}\n❌ Failed: {fail}"
        )
    except TelegramAPIError:
        pass


@router.message(Command("addvip"))
async def cmd_addvip(message: Message, command: CommandObject, bot: Bot):
    if not message.from_user or message.from_user.id != OWNER_ID:
        if message.chat.type == "private":
            await message.answer(TROLL)
        return
    parts = (command.args or "").split()
    if len(parts) != 2 or not re.fullmatch(r"-?\d+", parts[0]) or not parts[1].isdigit() or not (0 < int(parts[1]) <= 3650):
        await message.answer("Usage: <code>/addvip &lt;group_id&gt; &lt;days&gt;</code>")
        return
    gid, days = int(parts[0]), int(parts[1])
    expiry = await set_vip(gid, days)
    try:
        await bot.send_message(gid, f"💎 <b>VIP Activated!</b> Is group mein VIP {expiry:%d %b %Y} tak active hai. 🚀")
    except TelegramAPIError:
        pass
    await message.answer(f"✅ Group <code>{gid}</code> VIP till <b>{expiry:%d %b %Y}</b>")


@router.message(Command("delvip"))
async def cmd_delvip(message: Message, command: CommandObject):
    if not message.from_user or message.from_user.id != OWNER_ID:
        if message.chat.type == "private":
            await message.answer(TROLL)
        return
    arg = (command.args or "").strip()
    if not re.fullmatch(r"-?\d+", arg):
        await message.answer("Usage: <code>/delvip &lt;group_id&gt;</code>")
        return
    await db_exec('UPDATE "groups" SET is_vip=0, vip_expiry=NULL WHERE chat_id=?', (int(arg),))
    await message.answer(f"✅ VIP removed from <code>{arg}</code>")


@router.message(Command("vip"), F.chat.type.in_(GROUPS))
async def cmd_vip_status(message: Message):
    if await is_vip(message.chat.id):
        row = await db_one('SELECT vip_expiry FROM "groups" WHERE chat_id=?', (message.chat.id,))
        exp = row["vip_expiry"] or "lifetime"
        await message.reply(f"💎 <b>VIP Group</b> ✅\nValid till: <b>{esc(exp.replace('T', ' '))}</b>")
    else:
        await message.reply(
            "🆓 Ye group free tier pe hai.",
            reply_markup=kb([[btn("💎 Upgrade to VIP", url=f"https://t.me/{BOT_USERNAME}?start=vip")]]),
        )


# ============================================================
#               GROUP MODERATION (MIDDLEWARE)
# ============================================================
def detect_link(text: str, entities) -> bool:
    if LINK_RE.search(text):
        return True
    return any(e.type in ("url", "text_link") for e in entities)


def custom_bad_re(g: dict):
    raw = g.get("custom_badwords")
    if not raw:
        return None
    cached = CUSTOM_BAD_CACHE.get(g["chat_id"])
    if cached and cached[0] == raw:
        return cached[1]
    try:
        words = [w for w in json.loads(raw) if w]
    except (ValueError, TypeError):
        words = []
    rx = re.compile(r"(?<!\w)(?:" + "|".join(re.escape(w) for w in words) + r")(?!\w)", re.I) if words else None
    CUSTOM_BAD_CACHE[g["chat_id"]] = (raw, rx)
    return rx


async def moderate(message: Message) -> bool:
    """Returns True if the message was deleted."""
    g = await get_group(message.chat.id, message.chat.title)
    if not (g["antilink_enabled"] or g["antibadword_enabled"] or g["night_mode"]):
        return False
    if message.is_automatic_forward or await is_admin_msg(message):
        return False

    text = message.text or message.caption or ""
    entities = (message.entities or []) + (message.caption_entities or [])
    link = detect_link(text, entities)
    handle = (not text.startswith("/")) and bool(MENTION_RE.search(text))
    user = message.from_user
    who = mention(user.id, user.full_name) if user else "User"

    if g["night_mode"]:
        media = any((message.photo, message.video, message.animation, message.sticker, message.document,
                     message.video_note, message.voice, message.audio))
        if media or link or handle:
            await safe_delete(message)
            return True

    if g["antilink_enabled"] and (link or handle):
        if await safe_delete(message):
            try:
                delete_later(await message.answer(f"⚠️ {who}, yahan links / @username allowed nahi hain!"), 8)
            except TelegramAPIError:
                pass
            return True

    if g["antibadword_enabled"] and text:
        rx = custom_bad_re(g)
        if BUILTIN_BAD_RE.search(text) or (rx and rx.search(text)):
            if await safe_delete(message):
                try:
                    delete_later(await message.answer(f"⚠️ {who}, zubaan sambhal ke! Badwords allowed nahi hain."), 8)
                except TelegramAPIError:
                    pass
                return True
    return False


class GroupGuard(BaseMiddleware):
    async def __call__(self, handler, event, data):
        if isinstance(event, Message) and event.chat.type in GROUPS and event.from_user and not event.from_user.is_bot:
            try:
                await get_group(event.chat.id, event.chat.title)
                await remember_user(event.from_user)
                if await moderate(event):
                    return None
            except Exception:  # never let moderation errors kill the update
                log.exception("Moderation error")
        return await handler(event, data)


router.message.outer_middleware(GroupGuard())


@router.edited_message(F.chat.type.in_(GROUPS))
async def on_edited(message: Message):
    if message.from_user and not message.from_user.is_bot:
        try:
            await moderate(message)
        except Exception:
            log.exception("Moderation error (edit)")


# ============================================================
#                  GROUP ADMIN COMMANDS
# ============================================================
SETTING_LABELS = [
    ("welcome_enabled", "👋 Welcome"),
    ("antilink_enabled", "🔗 Anti-Link"),
    ("antibadword_enabled", "🤬 Anti-Badword"),
    ("captcha_enabled", "🤖 Join Captcha"),
    ("night_mode", "🌙 Night Mode"),
]


def settings_view(g: dict):
    rows = [
        [btn(f"{label}: {'ON ✅' if g[field] else 'OFF ❌'}", f"tg:{field}")]
        for field, label in SETTING_LABELS
    ]
    rows.append([btn("❌ Close", "tg:close")])
    text = (
        f"⚙️ <b>Group Settings</b>\n<b>{esc(g.get('title') or 'Group')}</b>\n\n"
        "Toggle karne ke liye buttons dabao 👇\n"
        "<i>Tip: Captcha &amp; welcome ke liye bot ko admin banao.</i>"
    )
    return text, kb(rows)


@router.message(Command("settings"), F.chat.type.in_(GROUPS))
async def cmd_settings(message: Message):
    if not await is_admin_msg(message):
        await message.reply("🚫 Sirf admins settings badal sakte hain!")
        return
    g = await get_group(message.chat.id, message.chat.title)
    text, markup = settings_view(g)
    await message.answer(text, reply_markup=markup)


@router.callback_query(F.data.startswith("tg:"))
async def cb_settings(cb: CallbackQuery, bot: Bot):
    chat = cb.message.chat
    if not (await is_admin(bot, chat.id, cb.from_user.id) or cb.from_user.id == OWNER_ID):
        await cb.answer("🚫 Sirf admins ke liye!", show_alert=True)
        return
    field = cb.data.split(":", 1)[1]
    if field == "close":
        await cb.answer()
        try:
            await cb.message.delete()
        except TelegramAPIError:
            pass
        return
    if field not in dict(SETTING_LABELS):
        await cb.answer()
        return
    await get_group(chat.id, chat.title)
    await db_exec(f'UPDATE "groups" SET {field} = 1 - {field} WHERE chat_id=?', (chat.id,))
    g = await get_group(chat.id)
    text, markup = settings_view(g)
    await edit(cb, text, markup)
    await cb.answer("Updated ✅")


@router.message(Command("warn"), F.chat.type.in_(GROUPS))
async def cmd_warn(message: Message, bot: Bot):
    t = await mod_prepare(message)
    if not t:
        return
    count = await add_warn(message.chat.id, t["id"], 1)
    if count >= MAX_WARNS:
        try:
            await bot.restrict_chat_member(
                message.chat.id, t["id"],
                permissions=ChatPermissions(can_send_messages=False),
                until_date=timedelta(hours=1),
            )
        except TelegramAPIError as e:
            await message.reply(f"❌ Mute nahi kar paya (bot ko 'Restrict members' right do): {esc(str(e))}")
            return
        await add_warn(message.chat.id, t["id"], -MAX_WARNS)
        await message.answer(
            f"🔇 {t['html']} ko {MAX_WARNS}/{MAX_WARNS} warnings mil gayi — <b>1 ghante</b> ke liye mute!",
            reply_markup=kb([[btn("🔊 Unmute", f"unmute:{t['id']}")]]),
        )
    else:
        await message.answer(f"⚠️ {t['html']} ko warning mili! (<b>{count}/{MAX_WARNS}</b>)")


@router.message(Command("unwarn"), F.chat.type.in_(GROUPS))
async def cmd_unwarn(message: Message):
    t = await mod_prepare(message)
    if not t:
        return
    count = await add_warn(message.chat.id, t["id"], -1)
    await message.answer(f"✅ {t['html']} ki ek warning hata di. (<b>{count}/{MAX_WARNS}</b>)")


@router.callback_query(F.data.startswith("unmute:"))
async def cb_unmute(cb: CallbackQuery, bot: Bot):
    chat = cb.message.chat
    if not (await is_admin(bot, chat.id, cb.from_user.id) or cb.from_user.id == OWNER_ID):
        await cb.answer("🚫 Sirf admins ke liye!", show_alert=True)
        return
    uid = int(cb.data.split(":")[1])
    try:
        await unrestrict(bot, chat.id, uid)
    except TelegramAPIError as e:
        await cb.answer(f"❌ Failed: {e}", show_alert=True)
        return
    await edit(cb, f"🔊 {mention(uid, 'User')} ko {esc(cb.from_user.full_name)} ne unmute kar diya.")
    await cb.answer("Unmuted ✅")


@router.message(Command("ban"), F.chat.type.in_(GROUPS))
async def cmd_ban(message: Message, bot: Bot):
    t = await mod_prepare(message)
    if not t:
        return
    try:
        await bot.ban_chat_member(message.chat.id, t["id"])
    except TelegramAPIError as e:
        await message.reply(f"❌ Ban fail (bot ko 'Ban users' right do): {esc(str(e))}")
        return
    await message.answer(f"🔨 {t['html']} ko ban kar diya gaya!")


@router.message(Command("unban"), F.chat.type.in_(GROUPS))
async def cmd_unban(message: Message, bot: Bot):
    t = await mod_prepare(message)
    if not t:
        return
    try:
        await bot.unban_chat_member(message.chat.id, t["id"], only_if_banned=True)
    except TelegramAPIError as e:
        await message.reply(f"❌ Unban fail: {esc(str(e))}")
        return
    await message.answer(f"✅ {t['html']} ko unban kar diya gaya!")


@router.message(Command("mute"), F.chat.type.in_(GROUPS))
async def cmd_mute(message: Message, command: CommandObject, bot: Bot):
    t = await mod_prepare(message)
    if not t:
        return
    mins = next((int(x) for x in (command.args or "").split() if x.isdigit()), 0)
    mins = min(mins, 525600)
    try:
        await bot.restrict_chat_member(
            message.chat.id, t["id"],
            permissions=ChatPermissions(can_send_messages=False),
            until_date=timedelta(minutes=mins) if mins else None,
        )
    except TelegramAPIError as e:
        await message.reply(f"❌ Mute fail (bot ko 'Restrict members' right do): {esc(str(e))}")
        return
    span = f"{mins} minute" if mins else "hamesha ke liye (jab tak unmute na ho)"
    await message.answer(
        f"🔇 {t['html']} ko <b>{span}</b> mute kar diya!",
        reply_markup=kb([[btn("🔊 Unmute", f"unmute:{t['id']}")]]),
    )


@router.message(Command("unmute"), F.chat.type.in_(GROUPS))
async def cmd_unmute(message: Message, bot: Bot):
    t = await mod_prepare(message)
    if not t:
        return
    try:
        await unrestrict(bot, message.chat.id, t["id"])
    except TelegramAPIError as e:
        await message.reply(f"❌ Unmute fail: {esc(str(e))}")
        return
    await message.answer(f"🔊 {t['html']} ab bol sakta hai!")


@router.message(Command("pin"), F.chat.type.in_(GROUPS))
async def cmd_pin(message: Message, bot: Bot):
    if not await is_admin_msg(message):
        await message.reply("🚫 Sirf admins ke liye!")
        return
    if not message.reply_to_message:
        await message.reply("↩️ Jis message ko pin karna hai uspe reply karo.")
        return
    try:
        await bot.pin_chat_message(message.chat.id, message.reply_to_message.message_id)
    except TelegramAPIError as e:
        await message.reply(f"❌ Pin fail (bot ko 'Pin messages' right do): {esc(str(e))}")


@router.message(Command("purge"), F.chat.type.in_(GROUPS))
async def cmd_purge(message: Message, bot: Bot):
    if not await is_admin_msg(message):
        await message.reply("🚫 Sirf admins ke liye!")
        return
    if not message.reply_to_message:
        await message.reply("↩️ Jis message se delete shuru karna hai uspe reply karo.")
        return
    ids = list(range(message.reply_to_message.message_id, message.message_id + 1))[-1000:]
    for i in range(0, len(ids), 100):
        try:
            await bot.delete_messages(message.chat.id, ids[i:i + 100])
        except TelegramAPIError as e:
            log.warning("Purge error: %s", e)
    try:
        delete_later(await message.answer("🧹 Purge complete!"), 5)
    except TelegramAPIError:
        pass


@router.message(Command("filter"), F.chat.type.in_(GROUPS))
async def cmd_filter(message: Message, command: CommandObject):
    if not await is_admin_msg(message):
        await message.reply("🚫 Sirf admins ke liye!")
        return
    parts = (command.args or "").split(maxsplit=1)
    reply = parts[1] if len(parts) > 1 else (
        (message.reply_to_message.text or message.reply_to_message.caption)
        if message.reply_to_message else None
    )
    if not parts or not reply:
        await message.reply("Usage: <code>/filter &lt;keyword&gt; &lt;reply text&gt;</code>")
        return
    kw = parts[0].lower()
    await db_exec(
        "INSERT INTO filters(chat_id, keyword, reply_text) VALUES(?,?,?) "
        "ON CONFLICT(chat_id, keyword) DO UPDATE SET reply_text=excluded.reply_text",
        (message.chat.id, kw, reply),
    )
    FILTER_CACHE.pop(message.chat.id, None)
    await message.reply(f"✅ Filter set: <code>{esc(kw)}</code>")


@router.message(Command("stopfilter"), F.chat.type.in_(GROUPS))
async def cmd_stopfilter(message: Message, command: CommandObject):
    if not await is_admin_msg(message):
        await message.reply("🚫 Sirf admins ke liye!")
        return
    kw = (command.args or "").strip().lower()
    if not kw:
        await message.reply("Usage: <code>/stopfilter &lt;keyword&gt;</code>")
        return
    await db_exec("DELETE FROM filters WHERE chat_id=? AND keyword=?", (message.chat.id, kw))
    FILTER_CACHE.pop(message.chat.id, None)
    await message.reply(f"🗑️ Filter removed: <code>{esc(kw)}</code>")


@router.message(Command("filters"), F.chat.type.in_(GROUPS))
async def cmd_filters(message: Message):
    flt = await get_filters(message.chat.id)
    if not flt:
        await message.reply("📭 Is group mein koi filter nahi hai.")
        return
    await message.reply("🔎 <b>Active Filters</b>\n" + "\n".join(f"• <code>{esc(k)}</code>" for k in flt))


@router.message(Command("setwelcome"), F.chat.type.in_(GROUPS))
async def cmd_setwelcome(message: Message, command: CommandObject):
    if not await is_admin_msg(message):
        await message.reply("🚫 Sirf admins ke liye!")
        return
    text = (command.args or "").strip()
    if not text:
        await message.reply("Usage: <code>/setwelcome Welcome {mention} to {group}!</code>\nPlaceholders: {mention} {name} {group}")
        return
    await get_group(message.chat.id, message.chat.title)
    await db_exec('UPDATE "groups" SET welcome_text=? WHERE chat_id=?', (text, message.chat.id))
    await message.reply("✅ Welcome message set ho gaya!")


async def _badword_edit(message: Message, command: CommandObject, add: bool):
    if not await is_admin_msg(message):
        await message.reply("🚫 Sirf admins ke liye!")
        return
    word = (command.args or "").strip().lower()
    if not word:
        await message.reply("Usage: <code>/addbadword &lt;word&gt;</code> or <code>/delbadword &lt;word&gt;</code>")
        return
    g = await get_group(message.chat.id, message.chat.title)
    try:
        words = json.loads(g["custom_badwords"]) if g["custom_badwords"] else []
    except ValueError:
        words = []
    if add and word not in words:
        words.append(word)
    if not add and word in words:
        words.remove(word)
    await db_exec('UPDATE "groups" SET custom_badwords=? WHERE chat_id=?', (json.dumps(words), message.chat.id))
    await message.reply(f"{'✅ Added' if add else '🗑️ Removed'}: <code>{esc(word)}</code>")


@router.message(Command("addbadword"), F.chat.type.in_(GROUPS))
async def cmd_addbad(message: Message, command: CommandObject):
    await _badword_edit(message, command, True)


@router.message(Command("delbadword"), F.chat.type.in_(GROUPS))
async def cmd_delbad(message: Message, command: CommandObject):
    await _badword_edit(message, command, False)


# ============================================================
#                  WELCOME & CAPTCHA
# ============================================================
async def send_welcome(bot: Bot, chat, user, g: dict):
    template = g.get("welcome_text") or DEFAULT_WELCOME
    text = (
        template.replace("{mention}", mention(user.id, user.full_name))
        .replace("{name}", esc(user.full_name))
        .replace("{group}", esc(chat.title or "this group"))
    )
    if not await is_vip(chat.id):
        text += f"\n\n<i>{PROMO}</i>"
    markup = kb([[add_me_btn()]])
    try:
        await bot.send_message(chat.id, text, reply_markup=markup)
    except TelegramAPIError:
        try:
            await bot.send_message(chat.id, esc(template), reply_markup=markup)
        except TelegramAPIError as e:
            log.warning("Welcome failed: %s", e)


async def captcha_timeout(bot: Bot, chat_id: int, user_id: int, msg_id: int):
    await asyncio.sleep(CAPTCHA_TIMEOUT)
    if PENDING_CAPTCHA.pop((chat_id, user_id), None) is None:
        return
    try:
        await bot.ban_chat_member(chat_id, user_id)
        await bot.unban_chat_member(chat_id, user_id, only_if_banned=True)
    except TelegramAPIError as e:
        log.warning("Captcha kick failed: %s", e)
    try:
        await bot.delete_message(chat_id, msg_id)
    except TelegramAPIError:
        pass


@router.chat_member(ChatMemberUpdatedFilter(JOIN_TRANSITION))
async def on_member_join(event: ChatMemberUpdated, bot: Bot):
    chat = event.chat
    user = event.new_chat_member.user
    if chat.type not in GROUPS or user.is_bot:
        return
    g = await get_group(chat.id, chat.title)
    await remember_user(user)
    if g["captcha_enabled"]:
        try:
            await bot.restrict_chat_member(chat.id, user.id, permissions=ChatPermissions(can_send_messages=False))
            msg = await bot.send_message(
                chat.id,
                f"👋 {mention(user.id, user.full_name)}, <b>{esc(chat.title or 'group')}</b> mein swagat hai!\n\n"
                f"🤖 <b>{CAPTCHA_TIMEOUT} seconds</b> mein neeche button dabao, warna kick ho jaoge.",
                reply_markup=kb([[btn("🤖 I am Human ✅", f"captcha:{user.id}")]]),
            )
            PENDING_CAPTCHA[(chat.id, user.id)] = msg.message_id
            spawn(captcha_timeout(bot, chat.id, user.id, msg.message_id))
            return
        except TelegramAPIError as e:
            log.warning("Captcha could not start (bot needs admin rights): %s", e)
    if g["welcome_enabled"]:
        await send_welcome(bot, chat, user, g)


@router.callback_query(F.data.startswith("captcha:"))
async def cb_captcha(cb: CallbackQuery, bot: Bot):
    uid = int(cb.data.split(":")[1])
    if cb.from_user.id != uid:
        await cb.answer("🚫 Ye button tere liye nahi hai!", show_alert=True)
        return
    chat = cb.message.chat
    PENDING_CAPTCHA.pop((chat.id, uid), None)
    try:
        await unrestrict(bot, chat.id, uid)
    except TelegramAPIError:
        await cb.answer("❌ Error! Admin se contact karo.", show_alert=True)
        return
    await cb.answer("✅ Verified! Welcome!")
    try:
        await cb.message.delete()
    except TelegramAPIError:
        pass
    g = await get_group(chat.id, chat.title)
    if g["welcome_enabled"]:
        await send_welcome(bot, chat, cb.from_user, g)


@router.my_chat_member(ChatMemberUpdatedFilter(JOIN_TRANSITION))
async def on_bot_added(event: ChatMemberUpdated, bot: Bot):
    if event.chat.type not in GROUPS:
        return
    await get_group(event.chat.id, event.chat.title)
    try:
        await bot.send_message(
            event.chat.id,
            "🔥 <b>Thanks for adding me!</b>\n\n"
            "⚙️ Mujhe <b>Admin</b> banao (Delete, Ban/Restrict, Pin rights ke saath) taaki moderation chale.\n"
            "📖 /help — saare commands · /settings — panel\n\n"
            f"{BRAND}",
        )
    except TelegramAPIError:
        pass


# ============================================================
#                  FUN ENGINE
# ============================================================
def daily_rng(key) -> random.Random:
    return random.Random(f"{key}:{date.today().isoformat()}")


async def fun_target(message: Message) -> dict:
    ts = await extract_targets(message)
    if ts:
        return ts[0]
    u = message.from_user
    return {"id": u.id, "name": u.full_name, "html": mention(u.id, u.full_name), "self": True}


@router.message(Command("roast"))
async def cmd_roast(message: Message):
    if not message.from_user or throttled(message.from_user.id):
        return
    t = await fun_target(message)
    if t["id"] == BOT_ID:
        await fun_reply(message, "😎 Mujhe roast karega? Pehle apna report card dekh le, phir aana!")
        return
    line = random.choice(ROASTS).replace("{target}", f"<b>{t['html']}</b>")
    head = "🔥 <b>ROAST TIME</b> 🔥\n\n"
    if t.get("self"):
        head += "<i>Kisi ko tag nahi kiya toh khud ko hi roast kar liya 😂</i>\n\n"
    await fun_reply(message, head + line)


@router.message(Command("aura"))
async def cmd_aura(message: Message):
    if not message.from_user or throttled(message.from_user.id):
        return
    t = await fun_target(message)
    rng = daily_rng(t["id"] or t["name"].lower())
    score = rng.randint(-9999, 10000)
    line = rng.choice(pick_tier(AURA_TIERS, score))
    text = f"✨ <b>AURA CHECK</b> ✨\n\n👤 {t['html']}\n🌌 Aura Score: <b>{score:+,}</b>\n\n{line}"
    if score >= 9000:
        text = "🚨 <b>AURA JACKPOT!</b> 🚨\n\n" + text
    await fun_reply(message, text, effect=score >= 9000)


@router.message(Command("ship"))
async def cmd_ship(message: Message):
    if not message.from_user or throttled(message.from_user.id):
        return
    ts = await extract_targets(message)
    me = message.from_user
    me_d = {"id": me.id, "name": me.full_name, "html": mention(me.id, me.full_name)}
    if len(ts) >= 2:
        a, b = ts[0], ts[1]
    elif len(ts) == 1:
        a, b = me_d, ts[0]
    else:
        await message.reply("Usage: <code>/ship @user1 @user2</code> ya kisi ke message pe reply karo 💘")
        return
    key = "|".join(sorted(str(x["id"] or x["name"].lower()) for x in (a, b)))
    pct = random.Random(key).randint(0, 100)
    verdict = pick_tier(SHIP_VERDICTS, pct)
    await fun_reply(
        message,
        f"💘 <b>LOVE METER</b> 💘\n\n<b>{a['html']}</b> ❤️ <b>{b['html']}</b>\n\n{bar(pct)}\n\n{verdict}",
    )


@router.message(Command("iq"))
async def cmd_iq(message: Message):
    if not message.from_user or throttled(message.from_user.id):
        return
    t = await fun_target(message)
    iq = random.randint(20, 200)
    await fun_reply(
        message,
        f"🧠 <b>IQ TEST</b>\n\n👤 {t['html']}\n📊 IQ: <b>{iq}</b>\n\n{pick_tier(IQ_REMARKS, iq)}",
    )


@router.message(Command("luck"))
async def cmd_luck(message: Message):
    if not message.from_user or throttled(message.from_user.id):
        return
    t = await fun_target(message)
    rng = daily_rng("luck:" + str(t["id"] or t["name"].lower()))
    pct = rng.randint(0, 100)
    colour = rng.choice(["Laal 🔴", "Neela 🔵", "Hara 🟢", "Peela 🟡", "Kaala ⚫", "Safed ⚪"])
    await fun_reply(
        message,
        f"🍀 <b>DAILY LUCK</b>\n\n👤 {t['html']}\n{bar(pct)}\n"
        f"🔢 Lucky number: <b>{rng.randint(1, 99)}</b>\n🎨 Lucky colour: <b>{colour}</b>\n\n{pick_tier(LUCK_REMARKS, pct)}",
    )


@router.message(Command("rank"), F.chat.type.in_(GROUPS))
async def cmd_rank(message: Message):
    if not message.from_user or throttled(message.from_user.id):
        return
    ts = await extract_targets(message)
    if ts and ts[0]["id"]:
        uid, disp = ts[0]["id"], ts[0]["html"]
    elif ts:
        await message.reply("🤷 Ye user mujhe abhi tak nahi mila.")
        return
    else:
        uid, disp = message.from_user.id, mention(message.from_user.id, message.from_user.full_name)
    row = await db_one("SELECT xp, level FROM user_xp WHERE chat_id=? AND user_id=?", (message.chat.id, uid))
    if not row:
        await fun_reply(message, f"📭 {disp} ke paas abhi 0 XP hai. Chat karo aur level badhao!")
        return
    xp, level = row["xp"], row["level"]
    prev, nxt = 50 * (level - 1) * level, 50 * level * (level + 1)
    pct = int((xp - prev) * 100 / max(1, nxt - prev))
    pos = (await db_one("SELECT COUNT(*) FROM user_xp WHERE chat_id=? AND xp>?", (message.chat.id, xp)))[0] + 1
    await fun_reply(
        message,
        f"🏅 <b>RANK CARD</b>\n\n👤 {disp}\n🎖️ Title: <b>{level_title(level)}</b>\n"
        f"⭐ Level: <b>{level}</b>\n💫 XP: <b>{xp}</b> / {nxt}\n{bar(pct)}\n🏆 Group Rank: <b>#{pos}</b>",
    )


@router.message(Command("top"), F.chat.type.in_(GROUPS))
async def cmd_top(message: Message):
    if not message.from_user or throttled(message.from_user.id):
        return
    rows = await db_all(
        "SELECT full_name, xp, level FROM user_xp WHERE chat_id=? ORDER BY xp DESC LIMIT 10", (message.chat.id,)
    )
    if not rows:
        await fun_reply(message, "📭 Abhi koi XP nahi hai. Chat shuru karo!")
        return
    medals = ["🥇", "🥈", "🥉"] + ["🔹"] * 7
    lines = [
        f"{medals[i]} <b>{esc(r['full_name'] or 'User')}</b> — Lv {r['level']} • {r['xp']} XP"
        for i, r in enumerate(rows)
    ]
    await fun_reply(message, "🏆 <b>TOP 10 ACTIVE MEMBERS</b>\n\n" + "\n".join(lines))


def make_math():
    kind = random.choice(MATH_TEMPLATES)
    if kind == "add_mul":
        a, b, c = random.randint(10, 99), random.randint(2, 12), random.randint(2, 12)
        return f"{a} + {b} × {c}", a + b * c
    if kind == "mul_sub":
        a, b, c = random.randint(3, 15), random.randint(3, 15), random.randint(1, 50)
        return f"{a} × {b} − {c}", a * b - c
    a, b, c = random.randint(5, 40), random.randint(5, 40), random.randint(2, 9)
    return f"({a} + {b}) × {c}", (a + b) * c


@router.message(Command("math"), F.chat.type.in_(GROUPS))
async def cmd_math(message: Message):
    if not message.from_user or throttled(message.from_user.id):
        return
    game = MATH_GAMES.get(message.chat.id)
    if game and time.time() < game["exp"]:
        await message.reply(f"⏳ Ek game already chal raha hai: <b>{game['q']} = ?</b>")
        return
    q, ans = make_math()
    MATH_GAMES[message.chat.id] = {"answer": ans, "q": q, "exp": time.time() + 120}
    await fun_reply(
        message,
        f"🧮 <b>MATH BATTLE!</b>\n\nPehla jo sahi answer bhejega usko <b>+{MATH_WIN_XP} XP</b> milega!\n\n"
        f"<b>{q} = ?</b>\n\n⏱️ 2 minutes hain tumhare paas!",
    )


# ============================================================
#     CATCH-ALL: MATH ANSWERS, FILTERS, XP (group text)
# ============================================================
@router.message(F.chat.type.in_(GROUPS), F.text, ~F.text.startswith("/"))
async def group_text(message: Message):
    user = message.from_user
    if not user or user.is_bot:
        return
    chat, text = message.chat, message.text

    # --- Math game ---
    game = MATH_GAMES.get(chat.id)
    if game:
        if time.time() >= game["exp"]:
            MATH_GAMES.pop(chat.id, None)
        elif re.fullmatch(r"-?\d{1,9}", text.strip()) and int(text.strip()) == game["answer"]:
            MATH_GAMES.pop(chat.id, None)
            xp, level, up = await add_xp(chat.id, user.id, user.full_name, MATH_WIN_XP)
            await fun_reply(
                message,
                f"🎉 <b>{mention(user.id, user.full_name)}</b> ne sahi answer diya (<b>{game['answer']}</b>)!\n"
                f"💫 +{MATH_WIN_XP} XP • Total: <b>{xp}</b> XP (Level {level})",
            )
            if up:
                await fun_reply(message, f"🆙 Level Up! Ab tu <b>Level {level}</b> — {level_title(level)}")
            return

    # --- Custom filters ---
    flt = await get_filters(chat.id)
    if flt:
        low = text.lower()
        for kw, reply in flt.items():
            if re.search(r"(?<!\w)" + re.escape(kw) + r"(?!\w)", low):
                try:
                    await safe_reply(message, reply)
                except TelegramAPIError as e:
                    log.warning("Filter reply failed: %s", e)
                break

    # --- XP ---
    key = (chat.id, user.id)
    now = time.time()
    if now - XP_COOLDOWN.get(key, 0) >= XP_COOLDOWN_SECONDS:
        XP_COOLDOWN[key] = now
        if len(XP_COOLDOWN) > 30000:
            XP_COOLDOWN.clear()
        xp, level, up = await add_xp(chat.id, user.id, user.full_name, XP_PER_MESSAGE)
        if up:
            await fun_reply(
                message,
                f"🎉 {mention(user.id, user.full_name)} ne <b>Level {level}</b> reach kiya!\n🎖️ Title: <b>{level_title(level)}</b>",
            )


@router.message(F.chat.type == "private", F.text)
async def private_fallback(message: Message):
    await message.answer("👋 Menu ke liye /start dabao!\n\n" + BRAND)


# ============================================================
#                        STARTUP
# ============================================================
async def on_error(event: ErrorEvent, bot: Bot):
    log.error("Unhandled error: %s", event.exception, exc_info=event.exception)
    upd = event.update
    msg = upd.message or (upd.callback_query.message if upd.callback_query else None)
    try:
        if msg is not None and msg.chat.type == "private":
            await bot.send_message(msg.chat.id, "⚠️ Kuch error aaya, owner ko bata diya gaya hai. Thodi der baad try karo.")
        await bot.send_message(OWNER_ID, f"🐞 <b>Bot error</b>\n<code>{esc(repr(event.exception)[:600])}</code>")
    except Exception:
        pass
    return True


@router.message(Command("ping"))
async def cmd_ping(message: Message):
    await message.reply("🏓 Pong! Bot zinda hai ⚡")


async def main():
    global BOT_USERNAME, BOT_ID
    if BOT_TOKEN == "YOUR_BOT_TOKEN":
        raise SystemExit("❌ Set BOT_TOKEN at the top of bot.py first!")
    await init_db()
    bot = Bot(
        token=BOT_TOKEN,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML, link_preview_is_disabled=True),
    )
    me = await bot.get_me()
    BOT_USERNAME, BOT_ID = me.username, me.id
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router)
    dp.errors.register(on_error)
    await bot.delete_webhook(drop_pending_updates=True)
    log.info("Bot @%s started. %s", BOT_USERNAME, BRAND)
    try:
        await bot.send_message(OWNER_ID, f"✅ <b>@{BOT_USERNAME} started!</b>\nSend /start to test.")
    except Exception as e:
        log.warning("Could not DM owner (check OWNER_ID / press Start on the bot): %s", e)
    try:
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    finally:
        await DB.close()
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        log.info("Bot stopped.")
