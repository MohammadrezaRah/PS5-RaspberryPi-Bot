try:
	import aiogram
	from dotenv import load_dotenv
	import asyncio
except ImportError:
	import module_installer
finally:
	import aiogram
	from dotenv import load_dotenv
	import asyncio

import os
import logging
from aiogram.exceptions import TelegramNetworkError
from aiogram import Router, types, F, Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, BotCommand

# خاموش کردن لاگ‌های اضافی
logging.basicConfig(level=logging.CRITICAL)

load_dotenv()
TOKEN = os.getenv("ABED_TOKEN")
if not TOKEN:
	raise ValueError("❌ توکن پیدا نشد!")

bot = Bot(token=TOKEN)
dp = Dispatcher(storage=MemoryStorage())
router = Router()

# اینجا لوپ ربات ذخیره میشه
bot_loop: asyncio.AbstractEventLoop | None = None


async def send_message(message):
	try:
		# async with bot: ❌ لازم نیست
		await bot.send_message(chat_id=841997231, text=message, parse_mode="HTML")
	except Exception as e:
		print(e)
		pass  # خطاها نادیده گرفته میشن


def logged(message: str):
	global bot_loop
	try:
		if bot_loop and bot_loop.is_running():
			# درست: ارسال به لوپ ترد ربات
			asyncio.run_coroutine_threadsafe(send_message(message), bot_loop)
		else:
			print("❌ Bot loop not ready for logging")
	except Exception as e:
		print(f"❌ Log Error: {e}")
		pass


def build_keyboard(path: str, page: int = 0):
	PAGE_SIZE = 10
	items = os.listdir(path)
	start = page * PAGE_SIZE
	end = start + PAGE_SIZE
	slice_items = items[start:end]

	keyboard = InlineKeyboardMarkup(inline_keyboard=[
		[InlineKeyboardButton(
			text=f"📂 {item}" if os.path.isdir(os.path.join(path, item)) else f"📄 {item}",
			callback_data=f"open:{path}|{item}"
		)] for item in slice_items
	])

	# دکمه‌های صفحه‌بندی
	nav_buttons = []
	if page > 0:
		nav_buttons.append(InlineKeyboardButton(text="⬅️ قبلی", callback_data=f"page:{path}|{page-1}"))
	if end < len(items):
		nav_buttons.append(InlineKeyboardButton(text="بعدی ➡️", callback_data=f"page:{path}|{page+1}"))

	if nav_buttons:
		keyboard.inline_keyboard.append(nav_buttons)

	# دکمه برگشت
	if os.path.abspath(path) != os.path.abspath("./checklist"):
		parent = os.path.dirname(path)
		keyboard.inline_keyboard.append([
			InlineKeyboardButton(text="🔙 برگشت", callback_data=f"open:{parent}|..")
		])

	return keyboard


@router.message(F.text == "/start")
async def start_command(message: types.Message, bot: Bot):
	base_path = "./checklist"
	kb = build_keyboard(base_path, page=0)
	await message.answer("📂 پوشه checklist:", reply_markup=kb)


@router.callback_query(F.data.startswith("page:"))
async def paginate_files(callback: types.CallbackQuery):
	path, page = callback.data.split(":", 1)[1].split("|")
	page = int(page)
	kb = build_keyboard(path, page)
	await callback.message.edit_reply_markup(reply_markup=kb)
	await callback.answer()


@router.callback_query(F.data.startswith("open:"))
async def open_item(callback: types.CallbackQuery):
	data = callback.data.split(":", 1)[1]
	path, item = data.split("|")

	if item == "..":  # برگشت به پوشه قبلی
		new_path = path
	else:
		new_path = os.path.join(path, item)

	if os.path.isdir(new_path):  # اگر فولدر بود → محتویاتش
		kb = build_keyboard(new_path, page=0)
		await callback.message.edit_text(f"📂 پوشه: {new_path}", reply_markup=kb)
	else:  # اگر فایل بود → محتوا
		try:
			with open(new_path, "r", encoding="utf-8") as f:
				content = f.read()
			if len(content) > 4000:  # تلگرام محدودیت ۴۰۹۶ کاراکتر داره
				await callback.message.answer(f"📄 {item} (بخشی از محتوا):\n\n{content[:4000]}")
			else:
				await callback.message.answer(f"📄 {item}:\n\n{content}")
		except Exception as e:
			await callback.message.answer(f"❌ خطا در خواندن فایل: {e}")

	await callback.answer()


async def set_commands(bot: Bot):
	commands = [
		BotCommand(command="start", description="نمایش فایل‌ها و پوشه‌ها")
	]
	await bot.set_my_commands(commands)


async def main():
	retries = 5
	for i in range(retries):
		try:
			global bot_loop
			bot_loop = asyncio.get_running_loop()
			# ست کردن دستورات قبل از polling
			await set_commands(bot)
			dp.include_router(router)
			await dp.start_polling(bot)

		except TelegramNetworkError:
			print(f"⏳ Retry {i + 1}/{retries} due to network error")
			# await asyncio.sleep(5)
	else:
		print("❌ Cannot connect to Telegram after retries")
		pass



if __name__ == "__main__":
	# try:
	# 	asyncio.run(main())
	# except Exception:
	# 	pass

	asyncio.run(main())

