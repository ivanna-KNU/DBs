from typing import List, Optional
from uuid import UUID
from datetime import date, time
import asyncpg
from repositories.base import BaseRepository


class TableRepository(BaseRepository):
    async def get_available_tables(self, reservation_date: date, reservation_time: time) -> List[asyncpg.Record]:
        return await self.call_function(
            'fn_get_available_tables',
            reservation_date,
            reservation_time,
            return_table=True
        )
    
    async def get_table_by_id(self, table_id: UUID) -> Optional[asyncpg.Record]:
        query = "SELECT * FROM tables WHERE id = $1"
        return await self.fetch_one(query, table_id)
    
    async def get_all_tables(self) -> List[asyncpg.Record]:
        query = "SELECT * FROM tables ORDER BY table_number"
        return await self.fetch_all(query)
    
    async def update_table_status(self, table_id: UUID, status: str) -> bool:
        query = "UPDATE tables SET status = $2 WHERE id = $1"
        result = await self.execute(query, table_id, status)
        return 'UPDATE' in result

