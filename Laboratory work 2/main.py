from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from database.postgres_connection import db
from database.mongodb_connection import mongodb
from database.redis_connection import redis_client
from api.routes import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    await db.connect()
    await mongodb.connect()
    await redis_client.connect()
    yield
    await db.disconnect()
    await mongodb.disconnect()
    await redis_client.disconnect()


app = FastAPI(
    title="Restaurant Management System - Lab 2",
    description="Database system with NoSQL integration (MongoDB + Redis)",
    version="2.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.get("/health")
async def health_check():
    return {
        "status": "ok",
        "message": "Restaurant Management System with NoSQL is running",
        "databases": {
            "postgres": "connected" if db.pool else "disconnected",
            "mongodb": "connected" if mongodb.client else "disconnected",
            "redis": "connected" if redis_client.client else "disconnected"
        }
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

