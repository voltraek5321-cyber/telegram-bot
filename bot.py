import asyncio
import json
import time
import random

from aiogram import Bot, Dispatcher
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart

TOKEN = "8518190048:AAH8R9L2oIxOK1Y6moZ9pzPmW6ZrawhR8Fw"
ADMIN_ID = 8480720247

bot = Bot(token=TOKEN)
dp = Dispatcher()

SAVE_FILE = "data.json"


# ---------- DATA ----------
def load():
    try:
        with open(SAVE_FILE, "r") as f:
            return json.load(f)
    except:
        return {}

def save():
    with open(SAVE_FILE, "w") as f:
        json.dump(data, f, indent=4)

data = load()


# ---------- USER ----------
def user(uid):
    uid = str(uid)

    if uid not in data:
        data[uid] = {
            "coins": 0,
            "xp": 0,
            "level": 1,
            "click": 1,
            "auto": 0,

            "last_click": 0,
            "last_roulette": 0,

            "streak": 0,
            "quests_done": 0,
            "refs": 0
        }

    defaults = {
        "coins": 0,
        "xp": 0,
        "level": 1,
        "click": 1,
        "auto": 0,
        "last_click": 0,
        "last_roulette": 0,
        "streak": 0,
        "quests_done": 0,
        "refs": 0
    }

    for k, v in defaults.items():
        if k not in data[uid]:
            data[uid][k] = v

    return data[uid]


# ---------- MENU ----------
def menu():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="👤 Профіль", callback_data="profile")],
        [InlineKeyboardButton(text="🖱 Клік", callback_data="click")],
        [InlineKeyboardButton(text="🎮 Рулетка", callback_data="roulette")],
        [InlineKeyboardButton(text="🎯 Квести", callback_data="quests")],
        [InlineKeyboardButton(text="👥 Реферали", callback_data="refs")],
        [InlineKeyboardButton(text="🏆 Топ", callback_data="top")]
    ])


# ---------- GAME ----------
def click(uid):
    u = user(uid)
    now = time.time()

    if now - u["last_click"] < 0.15:
        return "⛔ Спам"

    u["last_click"] = now

    bonus = 1
    msg = ""

    if random.randint(1, 100) <= 10:
        bonus = 3
        msg = "🔥 CRIT!"

    u["coins"] += u["click"] * bonus
    u["xp"] += 5

    if u["xp"] >= u["level"] * 100:
        u["level"] += 1
        u["click"] += 1
        u["xp"] = 0

    save()
    return f"+{u['click'] * bonus} 💰 {msg}"


def roulette(uid):
    u = user(uid)
    now = time.time()

    if now - u["last_roulette"] < 30:
        return "⏳ кулдаун"

    u["last_roulette"] = now

    r = random.randint(1, 100)

    if r == 1:
        u["coins"] += 1000
        res = "🔥 JACKPOT"
    elif r < 45:
        u["coins"] += 50
        res = "+50"
    else:
        u["coins"] -= 20
        res = "-20"

    save()
    return res


# ---------- HANDLERS ----------
@dp.message(CommandStart())
async def start(m: Message):
    user(m.from_user.id)
    save()

    await m.answer("🔥 TAPALKA CLEAN VERSION", reply_markup=menu())


@dp.callback_query()
async def cb(c: CallbackQuery):
    uid = str(c.from_user.id)
    u = user(uid)
    d = c.data

    if d == "profile":
        await c.message.answer(
            f"👤 PROFILE\n"
            f"💰 {u['coins']}\n"
            f"🏆 lvl {u['level']}\n"
            f"🖱 click {u['click']}"
        )

    elif d == "click":
        await c.message.answer(click(uid))

    elif d == "roulette":
        await c.message.answer(roulette(uid))

    elif d == "quests":
        if u["quests_done"] >= 5:
            await c.message.answer("🎯 всі квести виконано")
        else:
            reward = random.randint(50, 150)
            u["coins"] += reward
            u["quests_done"] += 1
            save()
            await c.message.answer(f"🎯 +{reward} ({u['quests_done']}/5)")

    elif d == "refs":
        link = f"https://t.me/YOUR_BOT?start={uid}"
        await c.message.answer(f"👥 refs: {u['refs']}\n{link}")

    elif d == "top":
        top = sorted(data.items(), key=lambda x: x[1]["coins"], reverse=True)[:5]

        txt = "🏆 TOP:\n\n"
        for i, (id_, u_) in enumerate(top, 1):
            txt += f"{i}. {id_} — {u_['coins']}💰\n"

        await c.message.answer(txt)

    await c.answer()


# ---------- AUTO ----------
async def auto():
    while True:
        for uid in data:
            data[uid]["coins"] += data[uid]["auto"]
        save()
        await asyncio.sleep(5)


async def main():
    asyncio.create_task(auto())
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())