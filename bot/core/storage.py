import json
import os
import asyncio
from typing import Dict, Any, Optional
from motor.motor_asyncio import AsyncIOMotorClient
from bot.core.config import settings

class Storage:
    def __init__(self):
        self.use_mongo = settings.USE_MONGODB
        self.json_path = "data/db.json"
        os.makedirs("data", exist_ok=True)
        if not os.path.exists(self.json_path):
            with open(self.json_path, 'w') as f:
                json.dump({"users": {}, "menus": [], "subscriptions": []}, f)
        
        self.client = None
        self.db = None
        if self.use_mongo:
            self.client = AsyncIOMotorClient(settings.MONGODB_URI)
            self.db = self.client.get_database("modular_bot")

    async def get_user(self, user_id: int) -> Optional[Dict[str, Any]]:
        if self.use_mongo:
            return await self.db.users.find_one({"user_id": user_id})
        else:
            async with asyncio.Lock():
                with open(self.json_path, 'r') as f:
                    data = json.load(f)
                return data["users"].get(str(user_id))

    async def update_user(self, user_id: int, update_data: Dict[str, Any]):
        if self.use_mongo:
            await self.db.users.update_one({"user_id": user_id}, {"$set": update_data}, upsert=True)
        else:
            async with asyncio.Lock():
                with open(self.json_path, 'r') as f:
                    data = json.load(f)
                user = data["users"].get(str(user_id), {})
                user.update(update_data)
                user["user_id"] = user_id
                data["users"][str(user_id)] = user
                with open(self.json_path, 'w') as f:
                    json.dump(data, f, indent=4)

    async def get_menus(self) -> list:
        if self.use_mongo:
            return await self.db.menus.find().to_list(None)
        else:
            with open(self.json_path, 'r') as f:
                data = json.load(f)
            return data.get("menus", [])

    async def save_menu(self, menu_data: Dict[str, Any]):
        if self.use_mongo:
            await self.db.menus.insert_one(menu_data)
        else:
            async with asyncio.Lock():
                with open(self.json_path, 'r') as f:
                    data = json.load(f)
                data["menus"].append(menu_data)
                with open(self.json_path, 'w') as f:
                    json.dump(data, f, indent=4)

storage = Storage()
