import os
import aiohttp
from aiogram import Bot, Dispatcher, types
from aiogram.types import InputFile
from aiogram.utils import executor

BOT_TOKEN = os.getenv("BOT_TOKEN")  # التوكن من Render

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher(bot)

user_links = {}

@dp.message_handler(lambda message: message.text and message.text.startswith("http"))
async def handle_link(message: types.Message):
    user_links[message.from_user.id] = {"url": message.text}
    await message.reply("✅ تم استلام الرابط.\n📌 أرسل لي اسم الملف الذي تريد حفظه به (بدون الامتداد).")

@dp.message_handler(lambda message: message.from_user.id in user_links and "url" in user_links[message.from_user.id])
async def handle_filename(message: types.Message):
    url = user_links[message.from_user.id]["url"]
    filename = message.text.strip()

    ext = os.path.splitext(url.split("?")[0])[1]
    if not ext:
        ext = ".bin"

    full_filename = f"{filename}{ext}"

    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    with open(full_filename, "wb") as f:
                        f.write(await resp.read())
                else:
                    await message.reply("❌ فشل التحميل، الرابط غير صالح.")
                    return

        await bot.send_document(chat_id=message.chat.id, document=InputFile(full_filename))
        os.remove(full_filename)
        await message.reply("✅ تم الإرسال وحذف الملف من السيرفر.")
    except Exception as e:
        await message.reply(f"⚠️ حدث خطأ: {e}")

    user_links.pop(message.from_user.id, None)


if __name__ == "__main__":
    print("🚀 البوت يعمل الآن...")
    executor.start_polling(dp, skip_updates=True)
