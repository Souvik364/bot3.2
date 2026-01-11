from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import Message
from bot.core.storage import storage
from bot.core.config import settings
from datetime import datetime

class SubscriptionMiddleware(BaseMiddleware):
    async def __call__(
        self,
        handler: Callable[[Message, Dict[str, Any]], Awaitable[Any]],
        event: Message,
        data: Dict[str, Any]
    ) -> Any:
        # Ignore commands that should be public or admin-only
        if event.text and event.text.startswith(("/start", "/help", "/subscribe", "/language", "/admin", "/status", "/cancel", "/welcome")):
            return await handler(event, data)
        
        # Check if user is admin - they bypass subscription check
        if event.from_user.id in settings.ADMIN_IDS:
            return await handler(event, data)
        
        user = await storage.get_user(event.from_user.id)
        if not user or user.get("status") != "premium":
            await event.answer("This feature requires a premium subscription. Use /subscribe to get access.")
            return

        # Check expiry
        expiry_str = user.get("expiry")
        if expiry_str and expiry_str != "Never":
            expiry_date = datetime.strptime(expiry_str, "%Y-%m-%d %H:%M:%S")
            if datetime.now() > expiry_date:
                await storage.update_user(event.from_user.id, {"status": "free"})
                await event.answer("Your subscription has expired. Please /subscribe again.")
                return

        return await handler(event, data)
