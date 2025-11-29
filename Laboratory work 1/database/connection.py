import asyncpg
from typing import Optional
from pydantic_settings import BaseSettings


class DatabaseSettings(BaseSettings):
    host: str = "localhost"
    port: int = 5432
    name: str = "restaurant_db"
    user: str = "postgres"
    password: str = "postgres"

    model_config = {
        "env_file": ".env",
        "env_prefix": "DB_"
    }


_settings = DatabaseSettings()


class Database:
    def __init__(self):
        self.pool: Optional[asyncpg.Pool] = None
    
    async def connect(self):
        self.pool = await asyncpg.create_pool(
            host=_settings.host,
            port=_settings.port,
            database=_settings.name,
            user=_settings.user,
            password=_settings.password,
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
        async with self.pool.acquire() as connection:
            return await connection.fetchval(f"SELECT {procedure_name}($1, $2, $3, $4, $5)", *args)
    
    def get_connection(self):
        return self.pool.acquire()


# Global database instance
db = Database()

