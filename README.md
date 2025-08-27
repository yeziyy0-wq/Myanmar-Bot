
# မြန်မာစာပြောတတ် Telegram Bot (Rude Mode ထည့်နိုင်)

**အင်္ဂါရပ်များ**
- မြန်မာစာကို အစုံပြောတတ် + အလိုအလျောက် ပြန်လည်တုံ့ပြန် (`/start` မလိုပါ)
- `Rude Mode` ကို ပြောင်းနိုင် — စကားထိုးကြမ်းကြမ်းဖြင့် ပြန်တမ်းတ `အသံထွက်` (အမြင်မကောင်း စကားများ)
- အမြောက်အများ သုံးခွင့်မရှိ/မကျေဆန်သော Hate Speech ကို ကာကွယ်ရန် filter ပါ
- Docker ဖြင့် run လုပ်လို့ရ၊ သာမာန် Python ဖြင့်လည်း run လုပ်နိုင်
- GitHub သို့ push လိုက်လျှင် GitHub Actions (ချန်) မပါပေမယ့် Heroku/Render/Docker သုံးလွယ်

> ဂమనချက် — ဒီ Bot သည် အကြမ်းဖက်စကားလုံးများကို ထုတ်ခွင့်ပေးနိုင်သော်လည်း
> လူစုခွားခြားလွန်ကျူးမှု (race/religion/gender… တို့ကို ဂೌரவလျော့ချပုံ) မျိုးကို
> အလိုအလျောက် ပိတ်ထားသည်။ အသုံးပြုသူက မတရားသုံးစွဲပါက တာဝန်ယူရန်လိုသည်။

---

## 1) Setup

### A. Python ဖြင့် (လွယ်ကူ)

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env        # token ထည့်ရန်
# .env ဖိုင်အတွင်း TELEGRAM_BOT_TOKEN=... ကို သင့် Bot Token ဖြင့် ပြင်ပါ
python bot.py
```

### B. Docker ဖြင့်

```bash
cp .env.example .env
# .env ထဲမှာ TELEGRAM_BOT_TOKEN=... ထည့်ပါ
docker build -t mm-telegram-bot .
docker run --env-file .env --name mm-telegram-bot --rm -p 8080:8080 mm-telegram-bot
```

> ဒီ sample က polling များသည့် သေးငယ်ပရိုဂျက်များအတွက် အဆင်ပြေပါတယ်။
> Webhook အသုံးပြုချင်ရင် README အောက်တွင် "Webhook" အခန်းကို စုတေ့ပါ။

---

## 2) Configuration

`.env` သို့မဟုတ် OS env vars တွင် အောက်ပါ key များ ထည့်နိုင်သည် —

- `TELEGRAM_BOT_TOKEN`  *(လိုအပ်သည်)* — BotFather က ပေးသော token
- `RUDE_MODE` *(အလိုရှိလျှင်)* — `true` / `false` (default: `true`)
- `REPLY_STYLE` *(အလိုရှိလျှင်)* — `chatty` | `short` | `mirror`
- `MAX_REPLY_LEN` *(အလိုရှိလျှင်)* — ဂဏန်း (default: 240)

---

## 3) Run on Heroku (အလိုရှိသူများ)

```bash
heroku create
heroku config:set TELEGRAM_BOT_TOKEN=xxxx
heroku config:set RUDE_MODE=true
git push heroku main
heroku logs --tail
```

> Heroku free tier မရှိပါက Render / Railway / Fly.io တို့သို့ Docker image ဖြင့်
> တင်နိုင်ပါသည်။

---

## 4) Webhook (အဆင့်မြင့်)

ဒီ repository သည် polling ဖြင့် run ဖြစ်သည်။ Webhook သုံးလိုပါက
`bot.py` ထဲမှ `run_polling()` ကို မှတ်ချက်ပြုထားပါ —
နှင့် `setup_webhook()` ကို အသုံးပြုနိုင်အောင် ပြင်ဆင်ထားသည်။
Reverse proxy/HTTPS domain တို့လိုအပ်ပါသည်။

---

## 5) Usage

- Bot ကို စကာစနစ်တင်ပြီးချိန်မှစ၍ users ၏ စာတိုင်းကို auto-reply ပြန်သည်
- RUDE MODE = true ဖြစ်လျှင် စကားထိုးကြမ်းကြမ်းဖြင့် (သို့) စော်ကားစကား ရောပြီး ပြန်တမ်းတ
- Hate speech / targeting group များလျှင် **auto-soften** လုပ်ပြီး ညွှန်ကြားချက်အဖြစ် ပြန်

---

## 6) License

MIT License — လိုသလိုပြုပြင်၍သုံးနိုင်သည် (အာမခံမရှိ).

---

## 7) Credit

Made for Burmese users who want a playful-banter bot ✨
