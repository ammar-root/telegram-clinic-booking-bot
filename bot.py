"""Telegram clinic booking bot (Arabic). Stdlib only: long polling via urllib.

Setup:
  1. Talk to @BotFather on Telegram, create a bot, copy its token.
  2. BOT_TOKEN=123:abc python3 bot.py

Flow: /start -> احجز -> pick service -> pick day -> pick free slot -> type name -> confirmed.
/mine shows the user's bookings, /cancel <id> cancels one.
"""
import json
import os
import time
import urllib.request
import urllib.parse

from booking import BookingStore, available_days, SERVICES

TOKEN = os.environ["BOT_TOKEN"]
API = f"https://api.telegram.org/bot{TOKEN}/"
store = BookingStore(os.environ.get("BOOKINGS_DB", "bookings.db"))
pending = {}  # chat_id -> {"service":..., "day":..., "slot":...}


def call(method, **params):
    data = urllib.parse.urlencode({k: json.dumps(v) if isinstance(v, (dict, list)) else v
                                   for k, v in params.items()}).encode()
    with urllib.request.urlopen(API + method, data=data) as r:
        return json.load(r)["result"]


def keyboard(rows):
    return {"inline_keyboard": [[{"text": t, "callback_data": c} for t, c in row] for row in rows]}


def send(chat_id, text, markup=None):
    params = {"chat_id": chat_id, "text": text}
    if markup:
        params["reply_markup"] = markup
    call("sendMessage", **params)


def on_message(msg):
    chat_id = msg["chat"]["id"]
    text = (msg.get("text") or "").strip()
    if text.startswith("/start"):
        pending.pop(chat_id, None)
        send(chat_id, "أهلاً بيك في عيادتنا. اختار اللي تحب تعمله:",
             keyboard([[("احجز ميعاد", "book")], [("حجوزاتي", "mine")]]))
    elif text.startswith("/mine"):
        show_mine(chat_id)
    elif text.startswith("/cancel"):
        parts = text.split()
        if len(parts) == 2 and parts[1].isdigit():
            ok = store.cancel(chat_id, int(parts[1]))
            send(chat_id, "اتلغى الحجز." if ok else "مفيش حجز بالرقم ده عندك.")
        else:
            send(chat_id, "ابعت /cancel وبعدها رقم الحجز، مثال: /cancel 3")
    elif chat_id in pending and pending[chat_id].get("await") == "name":
        p = pending.pop(chat_id)
        bid = store.book(chat_id, text, p["service"], p["day"], p["slot"])
        if bid:
            send(chat_id, f"تم الحجز يا {text}. {p['service']} يوم {p['day']} الساعة {p['slot']}. رقم حجزك {bid}.")
        else:
            send(chat_id, "المعاد ده اتحجز للأسف. جرب /start واحجز معاد تاني.")
    else:
        send(chat_id, "ابعت /start عشان تحجز ميعاد.")


def show_mine(chat_id):
    rows = store.my_bookings(chat_id)
    if not rows:
        send(chat_id, "مفيش حجوزات ليك. ابعت /start واحجز.")
        return
    lines = [f"{i}: {service} يوم {day} الساعة {slot} (رقم {bid})" for i, (bid, _n, service, day, slot) in enumerate(rows, 1)]
    send(chat_id, "حجوزاتك:\n" + "\n".join(lines) + "\nللإلغاء: /cancel رقم")


def on_callback(cb):
    chat_id = cb["message"]["chat"]["id"]
    data = cb["data"]
    call("answerCallbackQuery", callback_query_id=cb["id"])
    if data == "book":
        send(chat_id, "اختار الخدمة:", keyboard([[(s, f"svc:{s}")] for s in SERVICES]))
    elif data == "mine":
        show_mine(chat_id)
    elif data.startswith("svc:"):
        p = {"service": data[4:]}
        pending[chat_id] = p
        days = available_days()
        rows = [[(d.strftime("%a %d/%m"), f"day:{d.isoformat()}")] for d in days]
        send(chat_id, "اختار اليوم:", keyboard(rows))
    elif data.startswith("day:"):
        pending[chat_id]["day"] = data[4:]
        free = store.free_slots(data[4:])
        if not free:
            send(chat_id, "اليوم ده مليان. اختار يوم تاني من /start.")
            return
        rows = [[(s, f"slot:{s}") for s in free[i:i + 4]] for i in range(0, len(free), 4)]
        send(chat_id, "اختار المعاد:", keyboard(rows))
    elif data.startswith("slot:"):
        pending[chat_id]["slot"] = data[5:]
        pending[chat_id]["await"] = "name"
        send(chat_id, "اكتب اسمك:")


def main():
    offset = 0
    while True:
        try:
            for upd in call("getUpdates", offset=offset, timeout=30):
                offset = upd["update_id"] + 1
                if "message" in upd:
                    on_message(upd["message"])
                elif "callback_query" in upd:
                    on_callback(upd["callback_query"])
        except Exception as e:  # keep polling through transient errors
            print("error:", e, flush=True)
            time.sleep(3)


if __name__ == "__main__":
    main()
