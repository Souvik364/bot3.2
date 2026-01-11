from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from bot.utils.states import UserStates
from bot.data.strings import STRINGS
from bot.core.storage import storage
from bot.handlers.language import get_lang_keyboard

router = Router()

async def get_user_lang(user_id: int):
    user = await storage.get_user(user_id)
    return user.get("language", "en") if user else "en"

@router.message(CommandStart())
async def cmd_start(message: Message, state: FSMContext):
    user = await storage.get_user(message.from_user.id)
    if not user or "language" not in user:
        await message.answer(
            STRINGS["en"]["welcome"].format(name=message.from_user.full_name),
            reply_markup=get_lang_keyboard()
        )
        await state.set_state(UserStates.SELECT_LANGUAGE)
        # Initialize user in storage
        await storage.update_user(message.from_user.id, {
            "username": message.from_user.username,
            "full_name": message.from_user.full_name,
            "status": "free",
            "plan": "none",
            "expiry": "none"
        })
    else:
        lang = user["language"]
        await message.answer(
            STRINGS[lang]["welcome"].format(name=message.from_user.full_name),
            reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="/status"), KeyboardButton(text="/help")]], resize_keyboard=True)
        )
        await state.set_state(UserStates.MAIN_MENU)

@router.message(Command("help"))
async def cmd_help(message: Message):
    lang = await get_user_lang(message.from_user.id)
    await message.answer(STRINGS[lang]["help"])

@router.message(Command("status"))
async def cmd_status(message: Message):
    user = await storage.get_user(message.from_user.id)
    lang = user.get("language", "en")
    await message.answer(STRINGS[lang]["status"].format(
        plan=user.get("plan", "Free"),
        expiry=user.get("expiry", "Never")
    ))

@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext):
    await state.clear()
    lang = await get_user_lang(message.from_user.id)
    await message.answer(STRINGS[lang]["cancel"])

@router.message(Command("welcome"))
async def cmd_welcome(message: Message):
    # Just a variant of start for the requirement
    await cmd_start(message, None)
