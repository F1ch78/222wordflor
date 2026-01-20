from aiogram import Bot, Dispatcher, executor, types
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton
from config import TOKEN
from mapper import UPPER_MAP, NO_UPPER
import asyncio
import os
from dotenv import load_dotenv

load_dotenv()  # подгружает переменные из .env

TOKEN = os.getenv("TELEGRAM_TOKEN")


bot = Bot(token=TOKEN)
dp = Dispatcher(bot)




# Кнопка "старт"
start_keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
start_keyboard.add(KeyboardButton("старт"))

# Титульное сообщение

TITLE_TEXT = """
━━━━━━━━━━━━━━━━━━
     🏗 ДВУХЭТАЖНЫЙ ТЕКСТ
━━━━━━━━━━━━━━━━━━

Этот бот создаёт двухэтажный текст в одной строке:
над словом нижнего текста размещается слово верхнего текста.

пример:
Все Иⷫдⷧёⷶтⷩ по пⷢлⷶаⷡнⷩуⷪ
━━━━━━━━━━━━━━━━━━
Как пользоваться:

1) Пришли нижний текст
2) Пришли верхний текст (только кириллица)
3) Бот совместит их в двухэтажный текст

━━━━━━━━━━━━━━━━━━

Начнём.
Пришли основной текст.
━━━━━━━━━━━━━━━━━━
"""



user_state = {}

# --- ЛОГИКА ---

def convert_upper_word(word: str):
    result = []
    for ch in word.lower():
        if ch in NO_UPPER:
            result.append("")
        elif ch in UPPER_MAP:
            result.append(UPPER_MAP[ch])
        else:
            result.append("")
    return result


def merge_words(lower_word: str, upper_symbols: list):
    res = []
    for i, ch in enumerate(lower_word):
        if i < len(upper_symbols):
            res.append(ch + upper_symbols[i])
        else:
            res.append(ch)
    return "".join(res)


def merge_text(lower_text: str, upper_text: str):
    lower_words = lower_text.split(" ")
    upper_words = upper_text.lower().split(" ")

    result_words = []

    for i, lower_word in enumerate(lower_words):
        if i < len(upper_words):
            upper_symbols = convert_upper_word(upper_words[i])
            merged = merge_words(lower_word, upper_symbols)
        else:
            merged = lower_word

        result_words.append(merged)

    return " ".join(result_words)

# --- ОБРАБОТЧИКИ ---

@dp.message_handler(commands=["start"])
async def start(msg: types.Message):
    user_state[msg.from_user.id] = {"step": "lower"}
    await msg.answer(f"<code>{TITLE_TEXT}</code>", parse_mode="HTML", reply_markup=start_keyboard)



@dp.message_handler(lambda m: m.text.lower() == "старт")
async def start_button(msg: types.Message):
    user_state[msg.from_user.id] = {"step": "lower"}
    await msg.answer(TITLE_TEXT, reply_markup=start_keyboard)


@dp.message_handler()
async def handler(msg: types.Message):
    uid = msg.from_user.id

    if uid not in user_state:
        await msg.answer("Нажми «старт» для начала", reply_markup=start_keyboard)
        return

    # Принимаем НИЖНИЙ текст
    if user_state[uid]["step"] == "lower":
        user_state[uid]["lower_text"] = msg.text
        user_state[uid]["step"] = "upper"
        await msg.answer("Теперь пришли верхний текст")
        return

    # Принимаем ВЕРХНИЙ текст
    if user_state[uid]["step"] == "upper":
        lower_text = user_state[uid]["lower_text"]
        upper_text = msg.text

        result = merge_text(lower_text, upper_text)

        # Сообщение с результатом
        await msg.answer(f"<code>{result}</code>", parse_mode="HTML")

        # Сообщение с кнопкой
        await msg.answer("Хочешь сделать ещё? Нажми «старт»", reply_markup=start_keyboard)

        user_state.pop(uid)

if __name__ == "__main__":
    print("Бот запущен...")
    executor.start_polling(dp, skip_updates=True)
