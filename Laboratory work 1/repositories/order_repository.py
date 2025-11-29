from typing import List, Optional, Dict, Any
from uuid import UUID
import asyncpg
import json
from repositories.base import BaseRepository


class OrderRepository(BaseRepository):
    async def create_order(self, order_data: Dict[str, Any]) -> UUID:
        order_items_list = [
            {
                'menu_item_id': str(item['menu_item_id']),
                'quantity': item['quantity'],
                'special_instructions': item.get('special_instructions')
            }
            for item in order_data['order_items']
        ]
        
        order_id = await self.call_procedure(
            'sp_create_order',
            order_data.get('customer_id'),
            order_data['table_id'],
            order_data.get('waiter_id'),
            json.dumps(order_items_list),
            order_data.get('notes')
        )
        
        return order_id
    
    async def get_order_summary(self, order_id: UUID) -> Optional[asyncpg.Record]:
        query = "SELECT * FROM v_order_summary WHERE id = $1"
        return await self.fetch_one(query, order_id)
    
    async def get_all_order_summaries(self) -> List[asyncpg.Record]:
        query = "SELECT * FROM v_order_summary ORDER BY created_at DESC"
        return await self.fetch_all(query)
    
    async def get_order_by_id(self, order_id: UUID) -> Optional[asyncpg.Record]:
        query = """
            SELECT * FROM orders 
            WHERE id = $1 AND deleted_at IS NULL
        """
        return await self.fetch_one(query, order_id)
    
    async def get_order_items(self, order_id: UUID) -> List[asyncpg.Record]:
        query = """
            SELECT oi.*, mi.name as menu_item_name
            FROM order_items oi
            JOIN menu_items mi ON oi.menu_item_id = mi.id
            WHERE oi.order_id = $1
        """
        return await self.fetch_all(query, order_id)
    
    async def calculate_order_total(self, order_id: UUID) -> float:
        return await self.call_procedure('sp_calculate_order_total', order_id)
    
    async def update_order_status(self, order_id: UUID, status: str, updated_by: Optional[UUID] = None) -> bool:
        query = """
            UPDATE orders 
            SET status = $2, updated_by_user_id = $3
            WHERE id = $1 AND deleted_at IS NULL
        """
        result = await self.execute(query, order_id, status, updated_by)
        return 'UPDATE' in result
    
    async def soft_delete_order(self, order_id: UUID) -> bool:
        query = """
            UPDATE orders 
            SET deleted_at = CURRENT_TIMESTAMP
            WHERE id = $1 AND deleted_at IS NULL
        """
        result = await self.execute(query, order_id)
        return 'UPDATE' in result

