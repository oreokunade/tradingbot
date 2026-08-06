import redis
import json
from typing import Optional, Dict
from datetime import datetime, timedelta
import pickle

class RedisSessionManager:
    """Session management using Redis (optimized for DigitalOcean)"""
    
    def __init__(self):
        # Connect to Redis (running in Docker container)
        self.redis_client = redis.Redis(
            host='redis-cache',
            port=6379,
            db=0,
            decode_responses=False,
            socket_connect_timeout=5,
            socket_timeout=5
        )
        
        self.session_ttl = 3600 * 8  # 8 hours
        self.cache_ttl = 300  # 5 minutes
    
    async def save_session(self, session_id: str, session_data: Dict):
        """Save session to Redis with TTL"""
        serialized = pickle.dumps(session_data)
        self.redis_client.setex(
            f'session:{session_id}',
            self.session_ttl,
            serialized
        )
    
    async def get_session(self, session_id: str) -> Optional[Dict]:
        """Get session from Redis"""
        data = self.redis_client.get(f'session:{session_id}')
        if data:
            return pickle.loads(data)
        return None
    
    async def delete_session(self, session_id: str):
        """Delete session from Redis"""
        self.redis_client.delete(f'session:{session_id}')
    
    async def cache_trading_data(self, key: str, data: Dict, ttl: int = None):
        """Cache trading data (asset prices, signals, etc.)"""
        if not ttl:
            ttl = self.cache_ttl
        
        serialized = json.dumps(data)
        self.redis_client.setex(
            f'cache:{key}',
            ttl,
            serialized
        )
    
    async def get_cached_data(self, key: str) -> Optional[Dict]:
        """Get cached trading data"""
        data = self.redis_client.get(f'cache:{key}')
        if data:
            return json.loads(data.decode('utf-8'))
        return None
    
    async def increment_trade_counter(self, session_id: str, time_unit: str = 'day'):
        """Increment trade counter for session"""
        key = f'trades:{session_id}:{time_unit}'
        
        # Increment and get current count
        count = self.redis_client.incr(key)
        
        # Set TTL based on time unit
        if time_unit == 'day':
            # Expire at end of day (using user's timezone)
            seconds_until_midnight = self._seconds_until_midnight()
            self.redis_client.expire(key, seconds_until_midnight)
        elif time_unit == 'hour':
            self.redis_client.expire(key, 3600)
        
        return count
    
    def _seconds_until_midnight(self) -> int:
        """Calculate seconds until midnight (EST)"""
        now = datetime.now()
        midnight = datetime(now.year, now.month, now.day, 23, 59, 59)
        return int((midnight - now).total_seconds()) + 1
