from typing import Optional
import asyncpg
from database.connection import Database
from repositories.menu_repository import MenuRepository
from repositories.order_repository import OrderRepository
from repositories.inventory_repository import InventoryRepository
from repositories.table_repository import TableRepository


class ConnectionWrapper:
    def __init__(self, connection: asyncpg.Connection):
        self.connection = connection
    
    async def fetch(self, query: str, *args):
        return await self.connection.fetch(query, *args)
    
    async def fetchrow(self, query: str, *args):
        return await self.connection.fetchrow(query, *args)
    
    async def fetchval(self, query: str, *args):
        return await self.connection.fetchval(query, *args)
    
    async def execute(self, query: str, *args):
        return await self.connection.execute(query, *args)


class UnitOfWork:
    def __init__(self, db: Database):
        self.db = db
        self.connection: Optional[asyncpg.Connection] = None
        self.transaction: Optional[asyncpg.Transaction] = None
        self.menu: Optional[MenuRepository] = None
        self.orders: Optional[OrderRepository] = None
        self.inventory: Optional[InventoryRepository] = None
        self.tables: Optional[TableRepository] = None
    
    async def __aenter__(self):
        await self.begin()
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is None:
            if self.transaction:
                await self.transaction.commit()
        else:
            if self.transaction:
                await self.transaction.rollback()
        await self._cleanup()
    
    async def begin(self):
        if self.connection is None:
            self.connection = await self.db.pool.acquire()
            self.transaction = self.connection.transaction()
            await self.transaction.start()
            
            connection_wrapper = ConnectionWrapper(self.connection)
            self.menu = MenuRepository(connection_wrapper)
            self.orders = OrderRepository(connection_wrapper)
            self.inventory = InventoryRepository(connection_wrapper)
            self.tables = TableRepository(connection_wrapper)
    
    async def commit(self):
        if self.transaction:
            await self.transaction.commit()
            await self._cleanup()
    
    async def rollback(self):
        if self.transaction:
            await self.transaction.rollback()
            await self._cleanup()
    
    async def _cleanup(self):
        if self.connection:
            await self.db.pool.release(self.connection)
            self.connection = None
            self.transaction = None
            self.menu = None
            self.orders = None
            self.inventory = None
            self.tables = None

