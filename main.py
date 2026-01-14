import os
from aiogram import Bot, Dispatcher, types
from aiogram.types import LabeledPrice
from aiogram.utils import executor
from openai import OpenAI

BOT_TOKEN = os.getenv("BOT_TOKEN")
OPENAI_KEY = os.getenv("OPENAI_KEY")
PAYMENT_TOKEN = os.getenv("PAYMENT_TOKEN")

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)
client = OpenAI(api_key=OPENAI_KEY)

PAID_USERS = set()

@dp.message_handler(commands=['start'])
async def start(msg: types.Message):
    await msg.answer("🤖 ИИ бот\n💰 Доступ платный\nЦена: 199₽ / 10 запросов\nНажми /buy")

@dp.message_handler(commands=['buy'])
async def buy(msg: types.Message):
    prices = [LabeledPrice(label="10 генераций", amount=19900)]
    await bot.send_invoice(msg.chat.id, title="Доступ к ИИ",
                           description="10 генераций изображений",
                           provider_token=PAYMENT_TOKEN,
                           currency="RUB",
                           prices=prices, payload="ai_access")

@dp.pre_checkout_query_handler(lambda q: True)
async def checkout(pre_q: types.PreCheckoutQuery):
    await bot.answer_pre_checkout_query(pre_q.id, ok=True)

@dp.message_handler(content_types=types.ContentType.SUCCESSFUL_PAYMENT)
async def success(msg: types.Message):
    PAID_USERS.add(msg.chat.id)
    await msg.answer("✅ Оплата прошла! Пиши запрос.")

@dp.message_handler()
async def generate(msg: types.Message):
    if msg.chat.id not in PAID_USERS:
        await msg.answer("❌ Сначала оплати /buy")
        return
    await msg.answer("🧠 Генерирую...")
    img = client.images.generate(model="gpt-image-1", prompt=msg.text, size="1024x1024")
    await msg.answer_photo(img.data[0].url)

if __name__ == "__main__":
    executor.start_polling(dp)
