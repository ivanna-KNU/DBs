import json
from typing import List, Optional, Dict, Any
from uuid import UUID
from datetime import timedelta

from database.redis_connection import redis_client


class MenuCacheRedis:
    CACHE_TTL = 3600
    KEY_PREFIX = "menu"
    KEY_ACTIVE = f"{KEY_PREFIX}:active"
    KEY_ITEM = f"{KEY_PREFIX}:item"
    KEY_CATEGORY = f"{KEY_PREFIX}:category"
    KEY_POPULAR = f"{KEY_PREFIX}:popular"

    def __init__(self):
        self.client = None

    def _get_client(self):
        if not self.client:
            self.client = redis_client.get_client()
        return self.client

    async def cache_menu_item(self, item_id: UUID, item_data: Dict[str, Any], ttl: int = None) -> bool:
        client = self._get_client()
        key = f"{self.KEY_ITEM}:{item_id}"
        ttl = ttl or self.CACHE_TTL
        try:
            await client.setex(key, ttl, json.dumps(item_data, default=str))
            return True
        except Exception as e:
            print(f"Error caching menu item: {e}")
            return False

    async def get_menu_item(self, item_id: UUID) -> Optional[Dict[str, Any]]:
        client = self._get_client()
        key = f"{self.KEY_ITEM}:{item_id}"
        try:
            data = await client.get(key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            print(f"Error getting menu item from cache: {e}")
            return None

    async def cache_active_menu(self, menu_items: List[Dict[str, Any]], ttl: int = None) -> bool:
        client = self._get_client()
        ttl = ttl or self.CACHE_TTL
        try:
            await client.setex(self.KEY_ACTIVE, ttl, json.dumps(menu_items, default=str))
            return True
        except Exception as e:
            print(f"Error caching active menu: {e}")
            return False

    async def get_active_menu(self) -> Optional[List[Dict[str, Any]]]:
        client = self._get_client()
        try:
            data = await client.get(self.KEY_ACTIVE)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            print(f"Error getting active menu from cache: {e}")
            return None

    async def cache_category_menu(self, category_id: UUID, menu_items: List[Dict[str, Any]], ttl: int = None) -> bool:
        client = self._get_client()
        key = f"{self.KEY_CATEGORY}:{category_id}"
        ttl = ttl or self.CACHE_TTL
        try:
            await client.setex(key, ttl, json.dumps(menu_items, default=str))
            return True
        except Exception as e:
            print(f"Error caching category menu: {e}")
            return False

    async def get_category_menu(self, category_id: UUID) -> Optional[List[Dict[str, Any]]]:
        client = self._get_client()
        key = f"{self.KEY_CATEGORY}:{category_id}"
        try:
            data = await client.get(key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            print(f"Error getting category menu from cache: {e}")
            return None

    async def invalidate_menu_item(self, item_id: UUID) -> bool:
        client = self._get_client()
        key = f"{self.KEY_ITEM}:{item_id}"
        try:
            await client.delete(key)
            await client.delete(self.KEY_ACTIVE)
            keys = await client.keys(f"{self.KEY_CATEGORY}:*")
            if keys:
                await client.delete(*keys)
            return True
        except Exception as e:
            print(f"Error invalidating menu item cache: {e}")
            return False

    async def invalidate_all_menu_cache(self) -> bool:
        client = self._get_client()
        try:
            keys = await client.keys(f"{self.KEY_PREFIX}:*")
            if keys:
                await client.delete(*keys)
            return True
        except Exception as e:
            print(f"Error invalidating all menu cache: {e}")
            return False

    async def increment_menu_item_popularity(self, item_id: UUID, increment: float = 1.0) -> bool:
        client = self._get_client()
        try:
            await client.zincrby(self.KEY_POPULAR, increment, str(item_id))
            return True
        except Exception as e:
            print(f"Error incrementing menu item popularity: {e}")
            return False

    async def get_popular_menu_items(self, limit: int = 10) -> List[tuple]:
        client = self._get_client()
        try:
            items = await client.zrevrange(self.KEY_POPULAR, 0, limit - 1, withscores=True)
            return [(UUID(item_id), score) for item_id, score in items]
        except Exception as e:
            print(f"Error getting popular menu items: {e}")
            return []

    async def set_session_data(self, session_id: str, data: Dict[str, Any], ttl: int = 3600) -> bool:
        client = self._get_client()
        key = f"session:{session_id}"
        try:
            await client.setex(key, ttl, json.dumps(data, default=str))
            return True
        except Exception as e:
            print(f"Error setting session data: {e}")
            return False

    async def get_session_data(self, session_id: str) -> Optional[Dict[str, Any]]:
        client = self._get_client()
        key = f"session:{session_id}"
        try:
            data = await client.get(key)
            if data:
                return json.loads(data)
            return None
        except Exception as e:
            print(f"Error getting session data: {e}")
            return None

    async def delete_session(self, session_id: str) -> bool:
        client = self._get_client()
        key = f"session:{session_id}"
        try:
            await client.delete(key)
            return True
        except Exception as e:
            print(f"Error deleting session: {e}")
            return False

    async def check_rate_limit(self, key: str, limit: int, window: int) -> tuple[bool, int]:
        client = self._get_client()
        rate_key = f"rate_limit:{key}"
        try:
            current = await client.incr(rate_key)
            if current == 1:
                await client.expire(rate_key, window)
            return (current <= limit, limit - current if current <= limit else 0)
        except Exception as e:
            print(f"Error checking rate limit: {e}")
            return (True, limit)

