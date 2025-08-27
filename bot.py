
import os
import random
import re
import logging
from typing import List
from dotenv import load_dotenv

from fastapi import FastAPI
import uvicorn

from telegram import Update, Message, constants
from telegram.ext import (
    ApplicationBuilder, ContextTypes, MessageHandler, CommandHandler, filters
)

# --- Load env ---
load_dotenv()
TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "").strip()
RUDE_MODE = os.getenv("RUDE_MODE", "true").lower() in ["1","true","yes","y","on"]
REPLY_STYLE = os.getenv("REPLY_STYLE", "chatty").strip().lower()  # chatty | short | mirror
MAX_REPLY_LEN = int(os.getenv("MAX_REPLY_LEN", "240"))

if not TOKEN:
    raise SystemExit("Missing TELEGRAM_BOT_TOKEN. Put it in .env or environment.")

# --- Logging ---
logging.basicConfig(
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    level=logging.INFO
)
log = logging.getLogger("mm-bot")

# --- Mini HTTP for healthcheck (optional) ---
app = FastAPI()

@app.get("/")
def root():
    return {"ok": True, "bot": "mm-telegram-bot", "rude_mode": RUDE_MODE}

# --- Safety / Filter ---
GROUP_KEYWORDS = [
    # English generic protected groups (prevent directed hate content)
    "race","religion","gender","women","men","trans","gay","lesbian","black","white","jew","muslim","christian",
    # Burmese generic terms
    "ဘာသာ", "ပုဂ္ဂိုလ်ရေး", "မျိုးနွယ်", "လိင်",
]

def is_group_targeting(text: str) -> bool:
    t = text.lower()
    # naive pattern: if mentions any group keyword with insults close by
    insult_markers = ["stupid","idiot","dumb","trash","garbage","hate","kill","die","သတ်","အပင်း","မိုက်","နွံ","အရူး","အဟုတ်"]
    for kw in GROUP_KEYWORDS:
        if kw in t:
            for ins in insult_markers:
                if ins in t:
                    return True
    return False

# --- Rude phrase bank (non-hate; casual Burmese slang) ---
RUDE_INTERJECTIONS = [
    "ဟင်လား", "ဘာလို့လဲကွ", "အိုင်း", "ဟေ့", "ဒိမ်း", "တော်တော်", "ရယ်ပြီး", "အေးအေး",
    "ဘာဆိုင်က မေးတာလဲ", "လုပ်နေတဲ့အလုပ်ရော", "ကျော်ပြီ", "မင်းလည်းပဲ",
]

RUDE_TAILS = [
    "နားလည်သွားလား။", "အဲ့ဒါကတော့ သဘောပေါက်စရာပဲ။", "အောက်မေ့နှဲ့။", "မမှတ်မိသေးဘူးလား။",
    "အဲဒါလောက်ပဲ သိထား။", "စကားမိန့်မိန့်တော့ တော်တော်ရှင်းပြီ။", "အလွယ်တကူပဲ။",
]

SOFT_WARNINGS = [
    "အုပ်စုတစ်စုကို တိုက်ခိုက်အောင် မပြောရအုံးနဲ့၊ အေးအေးဆေးဆေး နိုင်ပါတယ်။",
    "Hate speech မဖြစ်အောင် စကားသုံးစွဲမှုကို သတိထားပေးပါ။",
    "တစ်ယောက်တည်းကိုသာ တိုက်ရိုက်ပြောရအောင်—အုပ်စုအားလုံးမဟုတ်ဘူးနော်။",
]

# --- Reply builders ---
def cut(s: str, n: int) -> str:
    return s if len(s) <= n else s[: n-1] + "…"

def rude_reply(user_text: str) -> str:
    # mirror a bit + spices
    mirrored = f"“{cut(user_text.strip(), 80)}” ဟော.."
    part_a = random.choice(RUDE_INTERJECTIONS)
    part_b = random.choice(RUDE_TAILS)
    # simple randomized templates
    templates = [
        f"{mirrored} {part_a} ဒီလောက်ကတော့ သိသင့်ပြီနော် — {part_b}",
        f"{part_a}? {mirrored} ဘာလို့ မသိသေးတာလဲ၊ တော်တော်လေးပေါ့ — {part_b}",
        f"{mirrored} အဲ့တာက အလွယ်တကူပဲ၊ မေးစရာမလိုအောင် ပြန်ပြောပြမယ် — {part_b}",
    ]
    return random.choice(templates)

def neutral_reply(user_text: str) -> str:
    # helpful, short Burmese explanation-ish
    base = f"မေးခွန်း: “{cut(user_text.strip(), 100)}”"
    tails = [
        "အကျဉ်းချုပ် ပြန်ရွေးချယ်၍ ဖြေပါပြီ။",
        "အကျဉ်းချုပ်နဲ့ ရှင်းပြထားပါတယ်။",
        "အရင်ဆုံး အဓိကကို ပြောပြပါ့မယ်။",
    ]
    return f"{base}\n{random.choice(tails)}"

def build_reply(user_text: str) -> str:
    if is_group_targeting(user_text):
        warn = random.choice(SOFT_WARNINGS)
        return f"{warn}\n\n{neutral_reply(user_text)}"
    if RUDE_MODE:
        msg = rude_reply(user_text)
    else:
        if REPLY_STYLE == "mirror":
            msg = f"“{cut(user_text.strip(), MAX_REPLY_LEN)}” ကို လက်ခံလိုက်ပါတယ်။"
        elif REPLY_STYLE == "short":
            msg = f"ရပါတယ်။ “{cut(user_text.strip(), 60)}”"
        else:
            msg = neutral_reply(user_text)
    return cut(msg, MAX_REPLY_LEN)

# --- Handlers ---
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    txt = (
        "မင်္ဂလာပါ — မြန်မာစာ Telegram Bot ပါ။ "
        f"RUDE_MODE={'ON' if RUDE_MODE else 'OFF'} — စာမေးလိုက်ပါ၊ အလိုအလျောက် ပြန်မယ်။"
    )
    await update.message.reply_text(txt)

async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    t = (
        "သုံးနည်း:\n"
        "- စာတိုက်ရိုက် မေးနိုင်ပြီး Bot က အလိုအလျောက် ပြန်တုံ့ပြန်မယ်။\n"
        "- Env variable `RUDE_MODE=true/false` နဲ့ စကားသ tón ပြောင်းနိုင်။\n"
        "- `REPLY_STYLE=chatty|short|mirror` တွေကို စမ်းကြည့်နိုင်။"
    )
    await update.message.reply_text(t)

async def echo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message: Message = update.message
    user_text = message.text or ""
    reply = build_reply(user_text)
    await message.reply_text(reply, parse_mode=constants.ParseMode.HTML, disable_web_page_preview=True)

def main():
    app = ApplicationBuilder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), echo))

    # Polling mode
    app.run_polling(allowed_updates=Update.ALL_TYPES, drop_pending_updates=True)

if __name__ == "__main__":
    # Run Telegram bot (polling) and FastAPI in the same process if desired.
    # For simplicity and portability, just run the bot. Container platforms
    # can still hit '/' when the process starts (uvicorn not strictly required).
    main()
