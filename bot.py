import os
import telebot
from telebot import types
from dotenv import load_dotenv
import database as db

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_ID = int(os.getenv("ADMIN_ID"))

bot = telebot.TeleBot(BOT_TOKEN)
user_state = {}

PROFESSIONS = ["💈 Sartarosh", "🩺 Shifokor", "🔧 Usta", "💅 Kosmetolog"]


# ================= START =================
@bot.message_handler(commands=["start"])
def start(message):
    if message.from_user.id == ADMIN_ID:
        admin_menu(message)
    else:
        user_menu(message)


# ================= MENUS =================
def user_menu(message):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("📝 Navbatga yozilish")
    kb.add("📋 Navbatim", "❌ Bekor qilish")
    bot.send_message(
        message.chat.id,
        "👋 Xush kelibsiz!\nNavbat botiga xush kelibsiz.",
        reply_markup=kb
    )


def admin_menu(message):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    kb.add("➡️ Keyingi mijoz")
    kb.add("📊 Statistika")
    bot.send_message(
        message.chat.id,
        "👨‍💼 Admin panel",
        reply_markup=kb
    )


# ================= USER FLOW =================
@bot.message_handler(func=lambda m: m.text == "📝 Navbatga yozilish")
def choose_profession(message):
    user_state[message.from_user.id] = {"step": "profession"}

    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for p in PROFESSIONS:
        kb.add(p)

    bot.send_message(
        message.chat.id,
        "❓ Qaysi kasb egasiga navbatga yozilasiz?",
        reply_markup=kb
    )


@bot.message_handler(func=lambda m: user_state.get(m.from_user.id, {}).get("step") == "profession")
def get_profession(message):
    if message.text not in PROFESSIONS:
        bot.send_message(message.chat.id, "❗ Iltimos tugmadan tanlang.")
        return

    user_state[message.from_user.id]["profession"] = message.text
    user_state[message.from_user.id]["step"] = "for_whom"

    kb = types.ReplyKeyboardMarkup(resize_keyboard=True, one_time_keyboard=True)
    kb.add("👤 O‘zim uchun", "👶 Boshqa odam uchun")

    bot.send_message(
        message.chat.id,
        "❓ Kim uchun navbatga yozilasiz?",
        reply_markup=kb
    )


@bot.message_handler(func=lambda m: user_state.get(m.from_user.id, {}).get("step") == "for_whom")
def get_for_whom(message):
    user_state[message.from_user.id]["for_whom"] = message.text
    user_state[message.from_user.id]["step"] = "name"

    bot.send_message(
        message.chat.id,
        "✍️ Ismni kiriting:",
        reply_markup=types.ReplyKeyboardRemove()
    )


@bot.message_handler(func=lambda m: user_state.get(m.from_user.id, {}).get("step") == "name")
def get_name(message):
    user_state[message.from_user.id]["name"] = message.text
    user_state[message.from_user.id]["step"] = "phone"
    bot.send_message(message.chat.id, "📞 Telefon raqamini kiriting:")


@bot.message_handler(func=lambda m: user_state.get(m.from_user.id, {}).get("step") == "phone")
def get_phone(message):
    data = user_state[message.from_user.id]

    db.add_user(
        message.from_user.id,
        data["profession"],
        data["for_whom"],
        data["name"],
        message.text
    )

    position = db.get_position(message.from_user.id)

    bot.send_message(
        message.chat.id,
        f"✅ Navbatga yozildingiz!\n\n"
        f"👨‍🔧 Kasb: {data['profession']}\n"
        f"👤 Kim uchun: {data['for_whom']}\n"
        f"🆔 Navbat raqami: {position}"
    )

    user_state.pop(message.from_user.id)


@bot.message_handler(func=lambda m: m.text == "📋 Navbatim")
def my_position(message):
    pos = db.get_position(message.from_user.id)
    if pos:
        bot.send_message(
            message.chat.id,
            f"⏳ Sizning navbatingiz: {pos}\nOldingizda {pos-1} kishi bor"
        )
    else:
        bot.send_message(message.chat.id, "❗ Siz navbatda emassiz.")


@bot.message_handler(func=lambda m: m.text == "❌ Bekor qilish")
def cancel(message):
    db.remove_user(message.from_user.id)
    bot.send_message(message.chat.id, "❌ Navbat bekor qilindi.")


# ================= ADMIN FLOW =================
@bot.message_handler(func=lambda m: m.text == "➡️ Keyingi mijoz" and m.from_user.id == ADMIN_ID)
def admin_choose_profession(message):
    kb = types.ReplyKeyboardMarkup(resize_keyboard=True)
    for p in PROFESSIONS:
        kb.add(p)

    bot.send_message(
        message.chat.id,
        "Qaysi kasb bo‘yicha keyingi mijoz?",
        reply_markup=kb
    )


@bot.message_handler(func=lambda m: m.text in PROFESSIONS and m.from_user.id == ADMIN_ID)
def next_client(message):
    user = db.get_next_user(message.text)

    if not user:
        bot.send_message(message.chat.id, "📭 Navbat bo‘sh.")
        return

    bot.send_message(
        user[1],
        "🔔 Navbatingiz keldi!\nIltimos hozir keling."
    )

    bot.send_message(
        message.chat.id,
        f"➡️ Keyingi mijoz:\n"
        f"👨‍🔧 Kasb: {user[2]}\n"
        f"👤 Kim uchun: {user[3]}\n"
        f"📝 Ism: {user[4]}\n"
        f"📞 Telefon: {user[5]}"
    )


@bot.message_handler(func=lambda m: m.text == "📊 Statistika" and m.from_user.id == ADMIN_ID)
def stats(message):
    queue = db.get_queue()
    bot.send_message(
        message.chat.id,
        f"📊 Hozir navbatda: {len(queue)} kishi"
    )


# ================= RUN =================
print("✅ Queue bot ishga tushdi...")
bot.infinity_polling()
