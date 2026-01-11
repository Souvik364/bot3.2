from aiogram import Router, F
from aiogram.types import Message
from aiogram.filters import Command

router = Router()

@router.message(Command("support"))
async def cmd_support(message: Message):
    user_id = message.from_user.id
    support_link = f"https://t.me/SupportBot_example?start=user_{user_id}"
    await message.answer(f"Click here to contact support: {support_link}\nYour User ID ({user_id}) is attached.")
