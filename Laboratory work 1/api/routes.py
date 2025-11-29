from fastapi import APIRouter, HTTPException, Depends
from fastapi.responses import HTMLResponse
from typing import List, Optional
from uuid import UUID
from datetime import date, time
from pydantic import BaseModel

from database.connection import db
from repositories.menu_repository import MenuRepository
from repositories.order_repository import OrderRepository
from repositories.inventory_repository import InventoryRepository
from repositories.table_repository import TableRepository
from services.unit_of_work import UnitOfWork
from database.models import OrderCreate, InventoryUpdate


router = APIRouter()


def get_menu_repo() -> MenuRepository:
    return MenuRepository(db)


def get_order_repo() -> OrderRepository:
    return OrderRepository(db)


def get_inventory_repo() -> InventoryRepository:
    return InventoryRepository(db)


def get_table_repo() -> TableRepository:
    return TableRepository(db)


@router.get("/menu", summary="Get active menu items")
async def get_menu(menu_repo: MenuRepository = Depends(get_menu_repo)):
    items = await menu_repo.get_active_menu_items()
    return [dict(item) for item in items]


@router.get("/menu/{item_id}", summary="Get menu item by ID")
async def get_menu_item(item_id: UUID, menu_repo: MenuRepository = Depends(get_menu_repo)):
    item = await menu_repo.get_menu_item_by_id(item_id)
    if not item:
        raise HTTPException(status_code=404, detail="Menu item not found")
    return dict(item)


@router.get("/menu/{item_id}/price", summary="Get menu item price")
async def get_menu_item_price(
    item_id: UUID,
    quantity: int = 1,
    menu_repo: MenuRepository = Depends(get_menu_repo)
):
    price = await menu_repo.get_menu_item_price(item_id, quantity)
    return {"item_id": str(item_id), "quantity": quantity, "price": float(price)}


@router.post("/orders", summary="Create new order")
async def create_order(order_data: OrderCreate, order_repo: OrderRepository = Depends(get_order_repo)):
    try:
        order_dict = order_data.model_dump()
        order_dict['order_items'] = [
            {
                'menu_item_id': item.menu_item_id,
                'quantity': item.quantity,
                'special_instructions': item.special_instructions
            }
            for item in order_data.order_items
        ]
        order_id = await order_repo.create_order(order_dict)
        return {"order_id": str(order_id), "message": "Order created successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/orders", summary="Get all order summaries")
async def get_all_orders(order_repo: OrderRepository = Depends(get_order_repo)):
    orders = await order_repo.get_all_order_summaries()
    return [dict(order) for order in orders]


@router.get("/orders/{order_id}", summary="Get order details")
async def get_order(order_id: UUID, order_repo: OrderRepository = Depends(get_order_repo)):
    order = await order_repo.get_order_summary(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order_dict = dict(order)
    items = await order_repo.get_order_items(order_id)
    order_dict['items'] = [dict(item) for item in items]
    
    return order_dict


@router.put("/orders/{order_id}/status", summary="Update order status")
async def update_order_status(
    order_id: UUID,
    status: str,
    order_repo: OrderRepository = Depends(get_order_repo)
):
    success = await order_repo.update_order_status(order_id, status)
    if not success:
        raise HTTPException(status_code=404, detail="Order not found")
    return {"message": "Order status updated successfully"}


@router.post("/orders/{order_id}/calculate", summary="Recalculate order total")
async def calculate_order_total(order_id: UUID, order_repo: OrderRepository = Depends(get_order_repo)):
    total = await order_repo.calculate_order_total(order_id)
    return {"order_id": str(order_id), "total_amount": float(total)}


@router.get("/inventory/low-stock", summary="Get low stock items")
async def get_low_stock(inventory_repo: InventoryRepository = Depends(get_inventory_repo)):
    items = await inventory_repo.get_low_stock_items()
    return [dict(item) for item in items]


@router.get("/inventory", summary="Get all inventory")
async def get_all_inventory(inventory_repo: InventoryRepository = Depends(get_inventory_repo)):
    items = await inventory_repo.get_all_inventory()
    return [dict(item) for item in items]


@router.post("/inventory/update", summary="Update inventory")
async def update_inventory(
    inventory_data: InventoryUpdate,
    updated_by: Optional[UUID] = None,
    inventory_repo: InventoryRepository = Depends(get_inventory_repo)
):
    try:
        data = inventory_data.model_dump()
        data['updated_by_user_id'] = updated_by
        inventory_id = await inventory_repo.update_inventory(data)
        return {"inventory_id": str(inventory_id), "message": "Inventory updated successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/tables", summary="Get all tables")
async def get_all_tables(table_repo: TableRepository = Depends(get_table_repo)):
    tables = await table_repo.get_all_tables()
    return [dict(table) for table in tables]


@router.get("/tables/available", summary="Get available tables")
async def get_available_tables(
    reservation_date: date,
    reservation_time: time,
    table_repo: TableRepository = Depends(get_table_repo)
):
    tables = await table_repo.get_available_tables(reservation_date, reservation_time)
    return [dict(table) for table in tables]


@router.get("/tables/{table_id}", summary="Get table by ID")
async def get_table(table_id: UUID, table_repo: TableRepository = Depends(get_table_repo)):
    table = await table_repo.get_table_by_id(table_id)
    if not table:
        raise HTTPException(status_code=404, detail="Table not found")
    return dict(table)


@router.post("/orders/complete", summary="Complete order with inventory update (Unit of Work)")
async def complete_order_with_inventory(
    order_id: UUID,
    inventory_updates: List[InventoryUpdate]
):
    async with UnitOfWork(db) as uow:
        success = await uow.orders.update_order_status(order_id, "paid")
        if not success:
            raise HTTPException(status_code=404, detail="Order not found")
        
        for inv_update in inventory_updates:
            data = inv_update.model_dump()
            await uow.inventory.update_inventory(data)
        
        return {"message": "Order completed and inventory updated successfully"}


@router.get("/", response_class=HTMLResponse, summary="Web interface")
async def web_interface():
    html_content = """
    <!DOCTYPE html>
    <html>
    <head>
        <title>Система управління рестораном</title>
        <style>
            body {
                font-family: Arial, sans-serif;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
            }
            h1 {
                color: #333;
                text-align: center;
            }
            .section {
                background: white;
                padding: 20px;
                margin: 20px 0;
                border-radius: 8px;
                box-shadow: 0 2px 4px rgba(0,0,0,0.1);
            }
            .section h2 {
                color: #555;
                border-bottom: 2px solid #4CAF50;
                padding-bottom: 10px;
            }
            button {
                background-color: #4CAF50;
                color: white;
                padding: 10px 20px;
                border: none;
                border-radius: 4px;
                cursor: pointer;
                margin: 5px;
            }
            button:hover {
                background-color: #45a049;
            }
            .result {
                margin-top: 10px;
                padding: 10px;
                background-color: #f9f9f9;
                border-radius: 4px;
                border-left: 4px solid #4CAF50;
            }
            pre {
                background-color: #f4f4f4;
                padding: 10px;
                border-radius: 4px;
                overflow-x: auto;
            }
            input, select {
                padding: 8px;
                margin: 5px;
                border: 1px solid #ddd;
                border-radius: 4px;
            }
        </style>
    </head>
    <body>
        <h1>🍽️ Система управління рестораном</h1>
        
        <div class="section">
            <h2>Операції з меню</h2>
            <button onclick="getMenu()">Отримати активні страви меню</button>
            <div id="menuResult" class="result"></div>
        </div>
        
        <div class="section">
            <h2>Операції з замовленнями</h2>
            <button onclick="getAllOrders()">Отримати всі замовлення</button>
            <div>
                <input type="text" id="orderId" placeholder="ID замовлення (UUID)">
                <button onclick="getOrder()">Отримати деталі замовлення</button>
            </div>
            <div id="orderResult" class="result"></div>
        </div>
        
        <div class="section">
            <h2>Операції зі складом</h2>
            <button onclick="getLowStock()">Товари з низькими запасами</button>
            <button onclick="getAllInventory()">Весь склад</button>
            <div id="inventoryResult" class="result"></div>
        </div>
        
        <div class="section">
            <h2>Операції зі столами</h2>
            <button onclick="getAllTables()">Отримати всі столи</button>
            <div>
                <input type="date" id="reservationDate">
                <input type="time" id="reservationTime">
                <button onclick="getAvailableTables()">Вільні столи</button>
            </div>
            <div id="tableResult" class="result"></div>
        </div>
        
        <script>
            const API_BASE = window.location.origin;
            
            async function getMenu() {
                try {
                    const response = await fetch(`${API_BASE}/menu`);
                    const data = await response.json();
                    document.getElementById('menuResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('menuResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }
            
            async function getAllOrders() {
                try {
                    const response = await fetch(`${API_BASE}/orders`);
                    const data = await response.json();
                    document.getElementById('orderResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('orderResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }
            
            async function getOrder() {
                const orderId = document.getElementById('orderId').value;
                if (!orderId) {
                    alert('Будь ласка, введіть ID замовлення');
                    return;
                }
                try {
                    const response = await fetch(`${API_BASE}/orders/${orderId}`);
                    const data = await response.json();
                    document.getElementById('orderResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('orderResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }
            
            async function getLowStock() {
                try {
                    const response = await fetch(`${API_BASE}/inventory/low-stock`);
                    const data = await response.json();
                    document.getElementById('inventoryResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('inventoryResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }
            
            async function getAllInventory() {
                try {
                    const response = await fetch(`${API_BASE}/inventory`);
                    const data = await response.json();
                    document.getElementById('inventoryResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('inventoryResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }
            
            async function getAllTables() {
                try {
                    const response = await fetch(`${API_BASE}/tables`);
                    const data = await response.json();
                    document.getElementById('tableResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('tableResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }
            
            async function getAvailableTables() {
                const date = document.getElementById('reservationDate').value;
                const time = document.getElementById('reservationTime').value;
                if (!date || !time) {
                    alert('Будь ласка, введіть дату та час');
                    return;
                }
                try {
                    const response = await fetch(
                        `${API_BASE}/tables/available?reservation_date=${date}&reservation_time=${time}`
                    );
                    const data = await response.json();
                    document.getElementById('tableResult').innerHTML = 
                        '<pre>' + JSON.stringify(data, null, 2) + '</pre>';
                } catch (error) {
                    document.getElementById('tableResult').innerHTML = 
                        '<p style="color: red;">Помилка: ' + error.message + '</p>';
                }
            }
        </script>
    </body>
    </html>
    """
    return html_content

