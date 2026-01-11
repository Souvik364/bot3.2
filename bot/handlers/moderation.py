from aiogram import Router, F
from aiogram.types import Message

router = Router()

KEYWORDS = {
    "hello": "Hi there! How can I help you today?",
    "price": "Check our plans with /subscribe",
    "support": "Contact our support bot: @SupportBot_example"
}

@router.message(F.text)
async def moderation_handler(message: Message):
    text = message.text.lower()
    
    # Keyword auto-reply
    for keyword, response in KEYWORDS.items():
        if keyword in text:
            await message.reply(response)
            return

    # Basic anti-spam (placeholder logic)
    # In a real bot, we'd use a TTL cache to track message frequency
