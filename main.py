import asyncio
import logging
import sys
from bot.core.bot import bot, dp
from bot.core.health import start_health_server
from bot.core.config import settings
from bot.handlers import user, language, admin, menu, payment, moderation, support
from bot.middlewares.subscription import SubscriptionMiddleware




# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    handlers=[logging.StreamHandler(sys.stdout)]
)

logger = logging.getLogger(__name__)

async def on_startup():
    logger.info("Bot is starting up...")
    # Register middlewares
    dp.message.outer_middleware(SubscriptionMiddleware())
    
    # Register routers
    dp.include_router(admin.router)
    dp.include_router(user.router)
    dp.include_router(language.router)
    dp.include_router(payment.router)
    dp.include_router(support.router)
    dp.include_router(menu.router)
    dp.include_router(moderation.router) # Moderation should be last as it has a catch-all filter


    
async def main():
    # Start health server immediately to satisfy Render's port scan
    await start_health_server()
    
    dp.startup.register(on_startup)
    
    try:
        logger.info("Starting polling...")
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"Error in main polling loop: {e}")
    finally:
        await bot.session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("Bot stopped!")
