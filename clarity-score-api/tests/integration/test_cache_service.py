import pytest
from app.services.cache_service import CacheService

@pytest.fixture
async def cache():
    return CacheService()

@pytest.mark.asyncio
class TestCacheService:
    
    async def test_set_and_get(self, cache):
        """Test basic set and get operations"""
        await cache.set("test_key", {"score": 85}, ttl=60)
        result = await cache.get("test_key")
        
        assert result is not None
        assert result["score"] == 85
    
    async def test_get_nonexistent_key(self, cache):
        """Test getting non-existent key returns None"""
        result = await cache.get("nonexistent_key_12345")
        
        assert result is None
    
    async def test_delete_key(self, cache):
        """Test key deletion"""
        await cache.set("delete_me", {"data": "test"})
        await cache.delete("delete_me")
        result = await cache.get("delete_me")
        
        assert result is None
    
    async def test_ttl_expiration(self, cache):
        """Test that TTL causes expiration"""
        import asyncio
        
        await cache.set("expire_test", {"data": "temp"}, ttl=1)
        
        # Should exist immediately
        result1 = await cache.get("expire_test")
        assert result1 is not None
        
        # Wait for expiration
        await asyncio.sleep(2)
        
        # Should be expired
        result2 = await cache.get("expire_test")
        assert result2 is None
    
    async def test_increment_counter(self, cache):
        """Test counter increment for rate limiting"""
        key = "rate_limit_test"
        
        count1 = await cache.increment(key)
        count2 = await cache.increment(key)
        count3 = await cache.increment(key, amount=5)
        
        assert count1 == 1
        assert count2 == 2
        assert count3 == 7