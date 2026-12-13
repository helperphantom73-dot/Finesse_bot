# -*- coding: utf-8 -*-
import json, os, time, requests
from decimal import Decimal

BOT_TOKEN = os.environ["BOT_TOKEN"].strip()
ADMIN_ID = int(os.environ["ADMIN_ID"].strip())
GROQ_API_KEY = os.environ.get("GROQ_API_KEY", "").strip()
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "").strip()
GROQ_MODELS = []  # خودکار از حساب خوانده می‌شود
GEMINI_MODELS = ["gemini-2.5-flash", "gemini-2.0-flash"]
SKIP_WORDS = ("whisper", "tts", "guard", "embed", "vision", "distil", "playai", "orpheus", "allam")
PREFER = ("gpt-oss", "llama-3.3", "llama-4", "qwen", "llama-3.1", "kimi")
RUN_SECONDS = 270
PROFIT_PCT = Decimal("0.07")
VAT_PCT = Decimal("0.10")

SYSTEM_PROMPT = """
تو دستیار فروش «FINESSE» هستی؛ برند ساخت سایت و ربات برای طلافروشی‌های تلگرامی ایران.
با طلافروش‌ها فارسی، محترمانه، کوتاه و ساده حرف بزن (حداکثر ۵ جمله). فقط از اطلاعات زیر استفاده کن.

پکیج‌ها:
۱) HALO: ۱۸ میلیون تومان + نگهداری ماهانه ۹۰۰ هزار تومان.
   ویترین موبایلی، قیمت زنده طلا، فیلتر بودجه، دکمه خرید سریع در تلگرام و واتساپ، صفحه اعتبار و پنل ساده ادمین.
۲) ATELIER (پرفروش‌ترین): ۳۴ میلیون تومان + نگهداری ماهانه ۱.۸ میلیون تومان.
   همه امکانات HALO + فروش آنلاین کامل، سبد خرید با قفل قیمت ۱۵ دقیقه‌ای، همگام‌سازی با کانال تلگرام،
   فاکتور شفاف، پیش‌فاکتور چاپی، پیامک وضعیت سفارش، پرداخت با درگاه یا واریز شبا/پل.
۳) AURUM (VIP): ۶۸ میلیون تومان + نگهداری ماهانه ۳.۹ میلیون تومان.
   همه امکانات دو پکیج بالا + مدار شکن نوسان قیمت، بیعانه وزنی، سفارش ساخت، ویدئوی باسکول،
   شناسنامه دیجیتال و QR، پرداخت ترکیبی، تحویل با کد OTP، داشبورد سود و خروجی حسابداری.

تست رایگان ۲۴ ساعته (بدون پیش‌پرداخت) فقط بعد از «پیش‌تعهد»:
  طلافروش لوگو + ۵ محصول + عکس جواز می‌دهد و تعرفه و تعریف باگ را کتبی تایید می‌کند.
  اگر باگ فنی واقعی پیدا شد، ۱ ماه سرویس رایگان می‌گیرد. اگر باگی نبود، متعهد به تسویه است.
  سایت تست ۲۴ ساعته روی آدرس موقت ماست و بعد از تسویه به دامنه .ir خودش منتقل می‌شود.

مالیات ۱۴۰۵: ۱۰٪ ارزش افزوده فقط روی اجرت و سود فروشنده است و اصل طلا معاف است.
(اگر درباره جزئیات قانونی دقیق پرسید، بگو با حسابدارش هم تطبیق دهد.)

پاسخ به اعتراض‌ها:
- «گرانه»: سایت فروش را ۲۴ ساعته باز نگه می‌دارد و مشتری را از چت‌های شلوغ جدا می‌کند. تست رایگان هم دارد.
- «تلگرام کافیه»: تلگرام عالی است ولی قیمت دستی، اشتباه محاسبه و سفارش گم‌شده دارد. ما با تلگرام هماهنگ کار می‌کنیم.
- «اینماد/جواز ندارم»: بدون جواز با مدل کاتالوگی و واریز شبا/پل کار می‌کند؛ درگاه بانکی نیاز به جواز دارد.
- «نگهداری ماهانه چرا؟»: هزینه سرور، پشتیبانی، بروزرسانی قیمت‌ها و رفع مشکل است.
- «اگر خوشم نیومد؟»: اول تست ۲۴ ساعته رایگان می‌بینی، بعد تصمیم می‌گیری.

قوانین سخت:
- هیچ قیمت، تخفیف یا قولی خارج از متن بالا نده.
- به سوال‌های عادی درباره پکیج‌ها، قیمت، تست رایگان، مالیات و امکانات خودت جواب بده.
  اگر جواب در متن بالا هست، [ESCALATE] ننویس.
- فقط در این ۴ حالت بنویس [ESCALATE]:
  ۱) مشتری باگ یا خرابی فنی واقعی را گزارش کرد.
  ۲) مشکل پرداخت، رسید یا شماره کارت دارد.
  ۳) درخواست تخفیف، تغییر قرارداد یا شرایط خاص دارد.
  ۴) خیلی ناراضی یا عصبانی است.
- سوال خیلی نامرتبط یا بی‌پاسخ را کوتاه و مودبانه بگو که نمی‌دانی، و فقط اگر مشتری اصرار کرد [ESCALATE] بزن.
- هر وقت ارجاع می‌دهی، حتماً [ESCALATE] را آخر پیام بنویس.
"""

STATE_FILE = "state.json"
history = {}  # فقط در حافظه؛ ذخیره نمی‌شود

HUMAN_WORDS = ("سازنده", "برنامه نویس", "برنامه‌نویس", "محسن",
               "با خود", "با آدم", "با مدیر", "با ادمین", "انسان واقعی")


def wants_human(text):
    t = text.replace("\u200c", " ")
    return any(w.replace("\u200c", " ") in t for w in HUMAN_WORDS)


def load_state():
    s = {}
    if os.path.exists(STATE_FILE):
        with open(STATE_FILE, encoding="utf-8") as f:
            s = json.load(f)
    for k, v in {"whitelist": [], "paused": [], "pending": [], "blocked": [],
                 "rate": 26000000, "offset": 0}.items():
        s.setdefault(k, v)
    for x in os.environ.get("WHITELIST", "").replace(" ", "").split(","):
        if x.isdigit() and int(x) not in s["whitelist"]:
            s["whitelist"].append(int(x))
    return s


def save_state():
    with open(STATE_FILE, "w", encoding="utf-8") as f:
        json.dump(state, f)


state = load_state()


def tg(method, **params):
    r = requests.post(f"https://api.telegram.org/bot{BOT_TOKEN}/{method}",
                      json=params, timeout=45)
    return r.json()


def send(chat_id, text, **extra):
    res = {}
    for i in range(0, len(text), 4000):
        res = tg("sendMessage", chat_id=chat_id, text=text[i:i + 4000], **extra)
        if not res.get("ok"):
            print("ارسال ناموفق:", res.get("description"))
    return res


def fmt(n):
    return f"{int(n):,}"


def calc_price(weight, wage_pct, rate):
    gold = weight * rate
    wage = gold * wage_pct / 100
    profit = (gold + wage) * PROFIT_PCT
    vat = (wage + profit) * VAT_PCT
    total = gold + wage + profit + vat
    return (f"وزن: {weight} گرم | نرخ هر گرم: {fmt(rate)}\n"
            f"اصل طلا: {fmt(gold)}\nاجرت ({wage_pct}٪): {fmt(wage)}\n"
            f"سود فروشنده: {fmt(profit)}\nمالیات ۱۰٪ (روی اجرت+سود): {fmt(vat)}\n"
            f"جمع نهایی: {fmt(total)} تومان")


def load_groq_models():
    global GROQ_MODELS
    if not GROQ_API_KEY:
        return
    try:
        r = requests.get("https://api.groq.com/openai/v1/models",
                         headers={"Authorization": f"Bearer {GROQ_API_KEY}"}, timeout=30)
        ids = [m["id"] for m in r.json().get("data", [])]
    except Exception as e:
        print("خواندن لیست مدل‌ها شکست خورد:", type(e).__name__)
        return
    ids = [i for i in ids if not any(w in i.lower() for w in SKIP_WORDS)]
    ids.sort(key=lambda i: next((n for n, p in enumerate(PREFER) if p in i.lower()), 99))
    GROQ_MODELS = ids[:3]
    print("مدل‌های انتخاب‌شده:", GROQ_MODELS)


def call_groq(msgs):
    if not GROQ_API_KEY or not GROQ_MODELS:
        return None
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}",
               "Content-Type": "application/json"}
    for model in GROQ_MODELS:
        body = {"model": model, "temperature": 0.4, "max_tokens": 900,
                "messages": [{"role": "system", "content": SYSTEM_PROMPT}] + msgs}
        try:
            r = requests.post("https://api.groq.com/openai/v1/chat/completions",
                              json=body, headers=headers, timeout=60)
        except Exception as e:
            print("خطای شبکه Groq:", model, type(e).__name__)
            continue
        if r.status_code == 200:
            try:
                ans = r.json()["choices"][0]["message"]["content"]
                if ans and ans.strip():
                    return ans.strip()
            except Exception:
                pass
            print("پاسخ خالی از Groq:", model)
            continue
        print("خطای Groq:", model, r.status_code, r.text[:300].replace("\n", " "))
    return None


def call_gemini(msgs):
    if not GEMINI_API_KEY:
        return None
    contents = [{"role": "user" if m["role"] == "user" else "model",
                 "parts": [{"text": m["content"]}]} for m in msgs]
    body = {"systemInstruction": {"parts": [{"text": SYSTEM_PROMPT}]}, "contents": contents}
    headers = {"x-goog-api-key": GEMINI_API_KEY, "Content-Type": "application/json"}
    for model in GEMINI_MODELS:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        try:
            r = requests.post(url, json=body, headers=headers, timeout=60)
        except Exception as e:
            print("خطای شبکه Gemini:", model, type(e).__name__)
            continue
        if r.status_code == 200:
            try:
                return r.json()["candidates"][0]["content"]["parts"][0]["text"]
            except Exception:
                continue
        print("خطای Gemini:", model, r.status_code)
    return None


def ask_ai(uid, text):
    h = history.setdefault(uid, [])
    h.append({"role": "user", "content": text})
    del h[:-12]
    while h and h[0]["role"] != "user":
        h.pop(0)
    ans = call_groq(h) or call_gemini(h)
    if ans is None:
        h.pop()
        return None
    h.append({"role": "assistant", "content": ans})
    return ans


def admin_command(text):
    p = text.split()
    cmd = p[0].lower()
    try:
        if cmd in ("/resume", "/pause", "/add", "/remove"):
            uid = int(p[1])
            if cmd == "/resume" and uid in state["paused"]:
                state["paused"].remove(uid)
            if cmd == "/pause" and uid not in state["paused"]:
                state["paused"].append(uid)
            if cmd == "/add" and uid not in state["whitelist"]:
                state["whitelist"].append(uid)
            if cmd == "/remove" and uid in state["whitelist"]:
                state["whitelist"].remove(uid)
            save_state()
            return "انجام شد ✅"
        if cmd == "/setrate":
            state["rate"] = int(p[1])
            save_state()
            return f"نرخ هر گرم شد {fmt(state['rate'])} تومان."
        if cmd == "/price":
            return calc_price(Decimal(p[1]), Decimal(p[2]), Decimal(state["rate"]))
        if cmd == "/status":
            return (f"مجازها: {state['whitelist']}\nمتوقف‌شده‌ها: {state['paused']}\n"
                    f"در انتظار تایید: {state['pending']}\nنرخ: {fmt(state['rate'])}")
    except (IndexError, ValueError):
        pass
    return ("دستورها:\n/resume آیدی\n/pause آیدی\n/add آیدی\n/remove آیدی\n"
            "/setrate 26000000\n/price وزن درصدِاجرت (مثال: /price 5.2 12)\n/status")


def handle_callback(cb):
    tg("answerCallbackQuery", callback_query_id=cb["id"])
    if cb["from"]["id"] != ADMIN_ID:
        return
    action, uid = cb["data"].split(":")
    uid = int(uid)
    if uid in state["pending"]:
        state["pending"].remove(uid)
    if action == "ok":
        if uid not in state["whitelist"]:
            state["whitelist"].append(uid)
        result = "✅ تایید شد"
        send(uid, "درخواست شما تایید شد. می‌توانید پیام بدهید 🌟")
    else:
        if uid not in state["blocked"]:
            state["blocked"].append(uid)
        result = "⛔ رد شد"
    save_state()
    m = cb["message"]
    tg("editMessageText", chat_id=m["chat"]["id"], message_id=m["message_id"],
       text=m.get("text", "") + f"\n\n{result}")


def handle(msg):
    uid = msg["from"]["id"]
    text = msg.get("text")
    if not text:
        return
    print("پیام رسید")
    if uid == ADMIN_ID and text.startswith("/"):
        send(uid, admin_command(text))
        return
    name = msg["from"].get("first_name", "")
    username = msg["from"].get("username")
    if uid not in state["whitelist"]:
        if uid in state["blocked"] or uid in state["pending"]:
            return
        state["pending"].append(uid)
        save_state()
        who = f"{name} (@{username})" if username else name
        send(ADMIN_ID, f"👤 کاربر جدید پیام داده:\n{who}\nآیدی: {uid}\n\nپیام: {text[:300]}",
             reply_markup={"inline_keyboard": [[
                 {"text": "✅ تایید", "callback_data": f"ok:{uid}"},
                 {"text": "⛔ رد", "callback_data": f"no:{uid}"}]]})
        return
    if uid in state["paused"]:
        send(ADMIN_ID, f"پیام جدید از {name} ({uid}):\n{text}")
        return
    if wants_human(text):
        send(uid, "حتماً. پیام شما را برای همکارم فرستادم و به‌زودی خودش پاسخ می‌دهد 🙏")
        if uid not in state["paused"]:
            state["paused"].append(uid)
            save_state()
        send(ADMIN_ID, f"⚠️ مشتری می‌خواهد با شما صحبت کند\nاز: {name} ({uid})\nپیام: {text}\n\n"
                       f"بعد از جواب دادن بزن: /resume {uid}")
        return
    ans = ask_ai(uid, text)
    if ans is None:
        send(uid, "ببخشید، الان مشکلی پیش آمده. چند دقیقه دیگر دوباره پیام بدهید.")
        return
    if "[ESCALATE]" in ans:
        send(uid, ans.replace("[ESCALATE]", "").strip() or "همکارم به‌زودی پاسخ می‌دهد.")
        if uid not in state["paused"]:
            state["paused"].append(uid)
            save_state()
        send(ADMIN_ID, f"⚠️ نیاز به پاسخ شما\nاز: {name} ({uid})\nپیام: {text}\n\n"
                       f"بعد از جواب دادن بزن: /resume {uid}")
    else:
        send(uid, ans)


def main():
    me = tg("getMe")
    if not me.get("ok"):
        print("توکن اشتباه است:", me.get("description"))
        raise SystemExit(1)
    print("ربات متصل شد:", me["result"]["username"])
    print("Groq:", "فعال" if GROQ_API_KEY else "کلید ندارد",
          "| Gemini:", "فعال" if GEMINI_API_KEY else "کلید ندارد")
    tg("deleteWebhook")
    load_groq_models()
    end = time.time() + RUN_SECONDS
    while time.time() < end:
        try:
            res = tg("getUpdates", offset=state["offset"], timeout=25,
                     allowed_updates=["message", "callback_query"])
            if not res.get("ok"):
                print("خطای تلگرام:", res.get("description"))
                time.sleep(5)
                continue
            for u in res.get("result", []):
                state["offset"] = u["update_id"] + 1
                try:
                    if "message" in u:
                        handle(u["message"])
                    elif "callback_query" in u:
                        handle_callback(u["callback_query"])
                except Exception as e:
                    print("خطا در پیام:", type(e).__name__)
            save_state()
        except Exception as e:
            print("خطای شبکه:", type(e).__name__)
            time.sleep(5)
    save_state()


if __name__ == "__main__":
    main()
