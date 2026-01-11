from aiohttp import web
from bot.core.config import settings
import asyncio
import logging

logger = logging.getLogger(__name__)

async def health_check(request):
    return web.Response(text="Bot is alive!", status=200)

async def start_health_server():
    app = web.Application()
    app.router.add_get("/", health_check)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", settings.PORT)
    
    try:
        await site.start()
        logger.info(f"Health server started on port {settings.PORT}")
    except Exception as e:
        logger.error(f"Failed to start health server: {e}")
