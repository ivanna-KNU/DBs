from typing import List, Optional
from uuid import UUID
import asyncpg
from repositories.base import BaseRepository


class MenuRepositorySQL(BaseRepository):
    async def get_active_menu_items(self) -> List[asyncpg.Record]:
        query = "SELECT * FROM v_active_menu_items ORDER BY display_order, name"
        return await self.fetch_all(query)

    async def get_menu_item_by_id(self, item_id: UUID) -> Optional[asyncpg.Record]:
        query = """
            SELECT * FROM menu_items
            WHERE id = $1 AND deleted_at IS NULL
        """
        return await self.fetch_one(query, item_id)

    async def get_menu_items_by_category(self, category_id: UUID) -> List[asyncpg.Record]:
        query = """
            SELECT * FROM v_active_menu_items
            WHERE category_id = $1
            ORDER BY name
        """
        return await self.fetch_all(query, category_id)

    async def get_menu_item_price(self, item_id: UUID, quantity: int = 1) -> float:
        return await self.call_function('fn_get_menu_item_price', item_id, quantity)

    async def create_menu_item(self, data: dict) -> UUID:
        query = """
            INSERT INTO menu_items (
                name, description, category_id, price, cost,
                is_available, preparation_time, image_url, updated_by_user_id
            ) VALUES ($1, $2, $3, $4, $5, $6, $7, $8, $9)
            RETURNING id
        """
        return await self.fetch_value(
            query,
            data['name'],
            data.get('description'),
            data['category_id'],
            data['price'],
            data.get('cost'),
            data.get('is_available', True),
            data.get('preparation_time'),
            data.get('image_url'),
            data.get('updated_by_user_id')
        )

    async def update_menu_item(self, item_id: UUID, data: dict) -> bool:
        query = """
            UPDATE menu_items
            SET name = COALESCE($2, name),
                description = COALESCE($3, description),
                category_id = COALESCE($4, category_id),
                price = COALESCE($5, price),
                cost = COALESCE($6, cost),
                is_available = COALESCE($7, is_available),
                preparation_time = COALESCE($8, preparation_time),
                updated_by_user_id = COALESCE($9, updated_by_user_id),
                updated_at = CURRENT_TIMESTAMP
            WHERE id = $1 AND deleted_at IS NULL
        """
        result = await self.execute(
            query,
            item_id,
            data.get('name'),
            data.get('description'),
            data.get('category_id'),
            data.get('price'),
            data.get('cost'),
            data.get('is_available'),
            data.get('preparation_time'),
            data.get('updated_by_user_id')
        )
        return 'UPDATE' in result

    async def soft_delete_menu_item(self, item_id: UUID) -> bool:
        query = """
            UPDATE menu_items
            SET deleted_at = CURRENT_TIMESTAMP
            WHERE id = $1 AND deleted_at IS NULL
        """
        result = await self.execute(query, item_id)
        return 'UPDATE' in result

