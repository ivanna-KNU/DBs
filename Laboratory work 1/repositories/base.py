from typing import Optional, List, Any
import asyncpg
from database.connection import Database


class BaseRepository:
    def __init__(self, db: Database):
        self.db = db
    
    async def fetch_all(self, query: str, *args) -> List[asyncpg.Record]:
        return await self.db.fetch(query, *args)
    
    async def fetch_one(self, query: str, *args) -> Optional[asyncpg.Record]:
        return await self.db.fetchrow(query, *args)
    
    async def fetch_value(self, query: str, *args) -> Any:
        return await self.db.fetchval(query, *args)
    
    async def execute(self, query: str, *args) -> str:
        return await self.db.execute(query, *args)
    
    async def call_function(self, function_name: str, *args, return_table: bool = False) -> Any:
        placeholders = ', '.join([f'${i+1}' for i in range(len(args))])
        query = f"SELECT * FROM {function_name}({placeholders})" if return_table else f"SELECT {function_name}({placeholders})"
        if return_table:
            return await self.db.fetch(query, *args)
        return await self.db.fetchval(query, *args)
    
    async def call_procedure(self, procedure_name: str, *args) -> Any:
        if len(args) == 0:
            query = f"SELECT {procedure_name}()"
            return await self.db.fetchval(query)
        placeholders = ', '.join([f'${i+1}' for i in range(len(args))])
        query = f"SELECT {procedure_name}({placeholders})"
        return await self.db.fetchval(query, *args)

