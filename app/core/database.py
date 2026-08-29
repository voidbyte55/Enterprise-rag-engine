from typing import Optional
import asyncpg
import redis.asyncio as redis
from app.core.config import settings

class DatabaseManager:
    def __init__(self):
        self.pg_pool: Optional[asyncpg.Pool] = None
        self.redis_client: Optional[redis.Redis] = None

    async def connect(self):
        # Initialize PostgreSQL connection pool
        self.pg_pool = await asyncpg.create_pool(
            dsn=settings.DATABASE_URL,
            min_size=5,
            max_size=20
        )
        # Initialize Redis client
        self.redis_client = redis.from_url(settings.REDIS_URL, decode_responses=False)

    async def disconnect(self):
        if self.pg_pool:
            await self.pg_pool.close()
        if self.redis_client:
            await self.redis_client.close()

db_manager = DatabaseManager()