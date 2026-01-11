from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from bot.core.storage import storage

router = Router()

@router.message(F.text == "More Menus")
async def show_dynamic_menus(message: Message):
    menus = await storage.get_menus()
    if not menus:
        await message.answer("No additional menus available.")
        return
    
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=m["name"])] for m in menus] + [[KeyboardButton(text="/start")]],
        resize_keyboard=True
    )
    await message.answer("Choose a menu:", reply_markup=kb)

@router.message(F.text)
async def handle_dynamic_menu(message: Message):
    # Only handle if the text matches a dynamic menu name
    menus = await storage.get_menus()
    for m in menus:
        if m["name"] == message.text:
            await message.answer(m["content"])
            return
    # If not a menu name, continue to next router
