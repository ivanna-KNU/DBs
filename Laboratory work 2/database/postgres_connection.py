import asyncpg
from typing import Optional
from config import db_settings


class Database:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None

    async def connect(self):
        self.pool = await asyncpg.create_pool(
            host=db_settings.host,
            port=db_settings.port,
            database=db_settings.name,
            user=db_settings.user,
            password=db_settings.password,
            min_size=1,
            max_size=10
        )

    async def disconnect(self):
        if self.pool:
            await self.pool.close()
            self.pool = None

    async def execute(self, query: str, *args):
        async with self.pool.acquire() as connection:
            return await connection.execute(query, *args)

    async def fetch(self, query: str, *args):
        async with self.pool.acquire() as connection:
            return await connection.fetch(query, *args)

    async def fetchrow(self, query: str, *args):
        async with self.pool.acquire() as connection:
            return await connection.fetchrow(query, *args)

    async def fetchval(self, query: str, *args):
        async with self.pool.acquire() as connection:
            return await connection.fetchval(query, *args)

    async def call_procedure(self, procedure_name: str, *args):
        if len(args) == 0:
            query = f"SELECT {procedure_name}()"
            return await self.fetchval(query)
        placeholders = ', '.join([f'${i+1}' for i in range(len(args))])
        query = f"SELECT {procedure_name}({placeholders})"
        return await self.fetchval(query, *args)

    def get_connection(self):
        return self.pool.acquire()


db = Database()

