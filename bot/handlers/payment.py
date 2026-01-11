import asyncio
from aiogram import Router, F
from aiogram.filters import Command
from aiogram.types import Message, ReplyKeyboardMarkup, KeyboardButton, ContentType, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from bot.utils.states import PaymentStates
from bot.data.strings import STRINGS
from bot.services.qr_service import qr_service
from bot.core.config import settings
from bot.core.bot import bot, dp
from bot.services.google_sheets import sheets_service
from bot.core.storage import storage

router = Router()

PLANS = {
    "1M": {"amount": 100, "label": "1 Month (₹100)"},
    "3M": {"amount": 250, "label": "3 Months (₹250)"},
}

@router.message(Command("subscribe"))
async def cmd_subscribe(message: Message, state: FSMContext):
    user_lang = "en" # Should be fetched from storage or context
    kb = ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text=p["label"])] for p in PLANS.values()] + [[KeyboardButton(text="Cancel")]],
        resize_keyboard=True
    )
    await message.answer(STRINGS[user_lang]["choose_plan"], reply_markup=kb)
    await state.set_state(PaymentStates.CHOOSING_PLAN)

@router.message(PaymentStates.CHOOSING_PLAN, F.text.in_([p["label"] for p in PLANS.values()]))
async def process_plan_selection(message: Message, state: FSMContext):
    plan_key = next(k for k, v in PLANS.items() if v["label"] == message.text)
    plan_data = PLANS[plan_key]
    
    await state.update_data(plan=plan_key, amount=plan_data["amount"])
    
    # Check if UPI_ID is test@upi to trigger fake QR
    is_test = settings.UPI_ID == "yourname@upi" or settings.UPI_ID == "test@upi"
    qr_file = qr_service.generate_upi_qr(settings.UPI_ID, plan_data["amount"], test_mode=is_test)
    
    user_lang = "en" # Simplified
    await message.answer_photo(
        qr_file,
        caption=STRINGS[user_lang]["payment_qr"].format(amount=plan_data["amount"]),
        reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="Cancel")]], resize_keyboard=True)
    )
    await state.set_state(PaymentStates.WAITING_SCREENSHOT)
    
    # Start 5-minute timer
    asyncio.create_task(payment_timer(message.from_user.id, state))

async def payment_timer(user_id: int, state: FSMContext):
    await asyncio.sleep(300) # 5 minutes
    current_state = await state.get_state()
    if current_state == PaymentStates.WAITING_SCREENSHOT:
        await state.clear()
        await bot.send_message(user_id, "Payment timer expired. Please try again with /subscribe")

@router.message(PaymentStates.WAITING_SCREENSHOT, F.photo)
async def process_screenshot(message: Message, state: FSMContext):
    data = await state.get_data()
    # Send for admin approval
    for admin_id in settings.ADMIN_IDS:
        await bot.send_photo(
            admin_id,
            message.photo[-1].file_id,
            caption=f"New Payment Entry:\nUser: {message.from_user.id} (@{message.from_user.username})\nPlan: {data['plan']}\nAmount: {data['amount']}",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="Approve", callback_query_data=f"approve_{message.from_user.id}_{data['plan']}")],
                [InlineKeyboardButton(text="Reject", callback_query_data=f"reject_{message.from_user.id}")]
            ])
        )
    
    user_lang = "en" # Simplified
    await message.answer(STRINGS[user_lang]["wait_approval"], reply_markup=ReplyKeyboardMarkup(keyboard=[[KeyboardButton(text="/start")]], resize_keyboard=True))
    await state.clear()

import validators
from datetime import datetime, timedelta

@router.message(PaymentStates.WAITING_EMAIL)
async def process_email(message: Message, state: FSMContext):
    email = message.text.strip()
    if not validators.email(email):
        await message.answer(STRINGS["en"]["invalid_email"])
        return
    
    data = await state.get_data()
    plan = data.get("plan", "1M")
    
    # Calculate expiry
    days = 30 if plan == "1M" else 90
    expiry_date = (datetime.now() + timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    
    # Update storage
    user_data = {
        "email": email,
        "plan": plan,
        "status": "premium",
        "expiry": expiry_date,
        "activation_date": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    await storage.update_user(message.from_user.id, user_data)
    
    # Sync to Google Sheets
    full_user = await storage.get_user(message.from_user.id)
    user_row = [
        str(message.from_user.id),
        message.from_user.full_name,
        message.from_user.username or "N/A",
        email,
        plan,
        "premium",
        user_data["activation_date"]
    ]
    asyncio.create_task(sheets_service.append_user(user_row))
    
    await message.answer(STRINGS["en"]["sub_activated"])
    await state.clear()
