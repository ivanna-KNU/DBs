from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from typing import Optional
from config import mongodb_settings


class MongoDB:
    def __init__(self):
        self.client: Optional[AsyncIOMotorClient] = None
        self.database: Optional[AsyncIOMotorDatabase] = None

    async def connect(self):
        self.client = AsyncIOMotorClient(mongodb_settings.connection_string)
        self.database = self.client[mongodb_settings.database]
        await self.client.admin.command('ping')

    async def disconnect(self):
        if self.client:
            self.client.close()
            self.client = None
            self.database = None

    def get_collection(self, collection_name: str):
        if self.database is None:
            raise RuntimeError("Database not connected")
        return self.database[collection_name]


mongodb = MongoDB()

