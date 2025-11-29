import redis.asyncio as redis
from typing import Optional
from config import redis_settings


class RedisClient:
    def __init__(self):
        self.client: Optional[redis.Redis] = None

    async def connect(self):
        self.client = redis.Redis(
            host=redis_settings.host,
            port=redis_settings.port,
            password=redis_settings.password if redis_settings.password else None,
            db=redis_settings.db,
            decode_responses=True
        )
        await self.client.ping()

    async def disconnect(self):
        if self.client:
            await self.client.close()
            self.client = None

    def get_client(self) -> redis.Redis:
        if not self.client:
            raise RuntimeError("Redis not connected")
        return self.client


redis_client = RedisClient()

