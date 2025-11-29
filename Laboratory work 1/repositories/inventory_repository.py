from typing import List, Optional
from uuid import UUID
import asyncpg
from repositories.base import BaseRepository


class InventoryRepository(BaseRepository):
    async def get_low_stock_items(self) -> List[asyncpg.Record]:
        query = "SELECT * FROM v_inventory_low_stock"
        return await self.fetch_all(query)
    
    async def get_inventory_by_ingredient(self, ingredient_id: UUID) -> Optional[asyncpg.Record]:
        query = """
            SELECT * FROM inventory 
            WHERE ingredient_id = $1
            ORDER BY created_at DESC
            LIMIT 1
        """
        return await self.fetch_one(query, ingredient_id)
    
    async def update_inventory(self, inventory_data: dict) -> UUID:
        inventory_id = await self.call_procedure(
            'sp_update_inventory',
            inventory_data['ingredient_id'],
            inventory_data['quantity_change'],
            inventory_data.get('unit_cost'),
            inventory_data.get('supplier_id'),
            inventory_data.get('updated_by_user_id')
        )
        return inventory_id
    
    async def get_all_inventory(self) -> List[asyncpg.Record]:
        query = """
            SELECT i.*, ing.name as ingredient_name, ing.unit,
                   s.name as supplier_name
            FROM inventory i
            JOIN ingredients ing ON i.ingredient_id = ing.id
            LEFT JOIN suppliers s ON i.supplier_id = s.id
            ORDER BY ing.name, i.created_at DESC
        """
        return await self.fetch_all(query)

