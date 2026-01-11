from aiogram import Router, F
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton
from aiogram.fsm.context import FSMContext
from bot.utils.states import UserStates
from bot.data.strings import STRINGS
from bot.core.storage import storage

router = Router()

def get_lang_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="English 🇺🇸"), KeyboardButton(text="Hindi 🇮🇳")],
            [KeyboardButton(text="Bengali 🇧🇩")]
        ],
        resize_keyboard=True
    )

@router.message(F.text.in_(["English 🇺🇸", "Hindi 🇮🇳", "Bengali 🇧🇩"]))
async def set_language(message: Message, state: FSMContext):
    lang_map = {
        "English 🇺🇸": "en",
        "Hindi 🇮🇳": "hi",
        "Bengali 🇧🇩": "bn"
    }
    lang_code = lang_map[message.text]
    await storage.update_user(message.from_user.id, {"language": lang_code})
    
    text = STRINGS[lang_code]["lang_changed"]
    await message.answer(text, reply_markup=ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="/start")]], 
        resize_keyboard=True
    ))
    await state.set_state(UserStates.MAIN_MENU)

@router.message(F.text == "/language")
async def cmd_language(message: Message, state: FSMContext):
    await message.answer("Please select your language:", reply_markup=get_lang_keyboard())
    await state.set_state(UserStates.SELECT_LANGUAGE)
