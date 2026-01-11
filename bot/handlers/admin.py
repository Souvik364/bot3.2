from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery
from bot.utils.filters import AdminFilter
from bot.core.storage import storage
from aiogram.fsm.context import FSMContext
from bot.core.bot import bot, dp
from bot.utils.states import AdminStates, PaymentStates
from bot.data.strings import STRINGS

router = Router()
router.message.filter(AdminFilter())

@router.message(Command("admin"))
async def cmd_admin(message: Message):
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Manage Menus", callback_query_data="admin_menus")],
        [InlineKeyboardButton(text="Subscription Stats", callback_query_data="admin_stats")]
    ])
    await message.answer("Admin Dashboard", reply_markup=kb)

@router.callback_query(F.data == "admin_menus")
async def process_manage_menus(callback: CallbackQuery, state: FSMContext):
    menus = await storage.get_menus()
    text = "Dynamic Menus:\n"
    for i, m in enumerate(menus):
        text += f"{i+1}. {m['name']} - {m['content'][:20]}...\n"
    
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Add Menu", callback_query_data="add_menu")],
        [InlineKeyboardButton(text="Back", callback_query_data="admin_back")]
    ])
    await callback.message.edit_text(text, reply_markup=kb)

@router.callback_query(F.data == "add_menu")
async def process_add_menu(callback: CallbackQuery, state: FSMContext):
    await callback.message.answer("Enter menu name:")
    await state.set_state(AdminStates.MANAGING_MENUS)

@router.callback_query(F.data.startswith("approve_"))
async def approve_payment(callback: CallbackQuery, state: FSMContext):
    _, user_id, plan = callback.data.split("_")
    user_id = int(user_id)
    
    # Update state for the user to wait for email
    user_state = dp.fsm.resolve_context(bot, user_id, user_id)
    await user_state.set_state(PaymentStates.WAITING_EMAIL)
    await user_state.update_data(plan=plan)
    
    await bot.send_message(user_id, STRINGS["en"]["collect_email"])
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"Payment for user {user_id} approved. Waiting for email.")

@router.callback_query(F.data.startswith("reject_"))
async def reject_payment(callback: CallbackQuery):
    _, user_id = callback.data.split("_")
    user_id = int(user_id)
    
    await bot.send_message(user_id, "Your payment was rejected by admin. Contact support if this is a mistake.")
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer(f"Payment for user {user_id} rejected.")

@router.message(AdminStates.REPLYING_TO_USER)
async def process_admin_reply(message: Message, state: FSMContext):
    data = await state.get_data()
    target_user_id = data.get("reply_to")
    if target_user_id:
        await bot.send_message(target_user_id, f"Support Reply:\n{message.text}")
        await message.answer("Reply sent!")
    await state.clear()
