import json
import numpy as np
import redis.asyncio as redis
from typing import Optional, Dict, Any

class SemanticCache:
    def __init__(self, redis_client: redis.Redis, threshold: float = 0.92):
        self.redis = redis_client
        self.threshold = threshold

    async def get(self, query_embedding: list[float]) -> Optional[Dict[str, Any]]:
        """
        Scans cached query embeddings and returns a cached response
        if cosine similarity exceeds the threshold.
        """
        keys = await self.redis.keys("cache:query:*")
        if not keys:
            return None

        q_vec = np.array(query_embedding, dtype=np.float32)
        q_norm = np.linalg.norm(q_vec)
        if q_norm == 0:
            return None

        best_score = -1.0
        best_payload = None

        for key in keys:
            cached_data = await self.redis.hgetall(key)
            if not cached_data or b"embedding" not in cached_data:
                continue

            stored_vec = np.array(json.loads(cached_data[b"embedding"]), dtype=np.float32)
            stored_norm = np.linalg.norm(stored_vec)
            
            if stored_norm > 0:
                sim = float(np.dot(q_vec, stored_vec) / (q_norm * stored_norm))
                if sim > best_score:
                    best_score = sim
                    best_payload = json.loads(cached_data[b"response"].decode("utf-8"))

        if best_score >= self.threshold:
            return {
                "hit": True, 
                "similarity": round(best_score, 4), 
                "data": best_payload
            }
        return None

    async def set(
        self, 
        query: str, 
        query_embedding: list[float], 
        response: Dict[str, Any], 
        ttl: int = 86400
    ):
        """
        Stores query embedding along with its synthesized response.
        Default TTL is 24 hours (86400 seconds).
        """
        key = f"cache:query:{hash(query)}"
        mapping = {
            "query": query,
            "embedding": json.dumps(query_embedding),
            "response": json.dumps(response)
        }
        await self.redis.hset(key, mapping=mapping)
        await self.redis.expire(key, ttl)