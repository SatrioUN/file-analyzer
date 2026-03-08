"""
Caching utilities
"""

import json
import time
import hashlib
from pathlib import Path
from typing import Any, Optional
from collections import OrderedDict

from .logger import logger


class LRUCache:
    """Least Recently Used Cache implementation"""
    
    def __init__(self, max_size: int = 100, ttl: int = 3600):
        """
        Initialize LRU cache
        
        Args:
            max_size: Maximum number of items in cache
            ttl: Time to live in seconds
        """
        self.max_size = max_size
        self.ttl = ttl
        self.cache = OrderedDict()
        self.timestamps = {}
    
    def get(self, key: str) -> Optional[Any]:
        """Get item from cache"""
        if key not in self.cache:
            return None
        
        # Check TTL
        if time.time() - self.timestamps.get(key, 0) > self.ttl:
            self.delete(key)
            return None
        
        # Move to end (most recently used)
        self.cache.move_to_end(key)
        return self.cache[key]
    
    def set(self, key: str, value: Any):
        """Set item in cache"""
        if key in self.cache:
            self.cache.move_to_end(key)
        else:
            if len(self.cache) >= self.max_size:
                # Remove least recently used
                self.cache.popitem(last=False)
        
        self.cache[key] = value
        self.timestamps[key] = time.time()
    
    def delete(self, key: str):
        """Delete item from cache"""
        if key in self.cache:
            del self.cache[key]
        if key in self.timestamps:
            del self.timestamps[key]
    
    def clear(self):
        """Clear all cache"""
        self.cache.clear()
        self.timestamps.clear()
    
    def __contains__(self, key: str) -> bool:
        return key in self.cache


class FileCache:
    """File-based cache implementation"""
    
    def __init__(self, cache_dir: Path, ttl: int = 3600):
        """
        Initialize file cache
        
        Args:
            cache_dir: Directory to store cache files
            ttl: Time to live in seconds
        """
        self.cache_dir = Path(cache_dir)
        self.ttl = ttl
        self.cache_dir.mkdir(parents=True, exist_ok=True)
    
    def _get_cache_key(self, file_path: str) -> str:
        """Generate cache key for file"""
        path = Path(file_path)
        if path.exists():
            stat = path.stat()
            key_data = f"{file_path}:{stat.st_size}:{stat.st_mtime}"
        else:
            key_data = file_path
        
        return hashlib.sha256(key_data.encode()).hexdigest()
    
    def _get_cache_path(self, cache_key: str) -> Path:
        """Get cache file path"""
        return self.cache_dir / f"{cache_key}.json"
    
    def get(self, file_path: str) -> Optional[Any]:
        """Get cached result"""
        cache_key = self._get_cache_key(file_path)
        cache_path = self._get_cache_path(cache_key)
        
        if not cache_path.exists():
            return None
        
        # Check age
        age = time.time() - cache_path.stat().st_mtime
        if age > self.ttl:
            cache_path.unlink()
            return None
        
        try:
            with open(cache_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return None
    
    def set(self, file_path: str, data: Any):
        """Cache result"""
        cache_key = self._get_cache_key(file_path)
        cache_path = self._get_cache_path(cache_key)
        
        try:
            with open(cache_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, default=str, indent=2)
        except Exception as e:
            logger.debug(f"Cache write failed: {e}")
    
    def clear(self):
        """Clear all cache files"""
        for cache_file in self.cache_dir.glob("*.json"):
            cache_file.unlink()
    
    def cleanup(self, max_age: Optional[int] = None):
        """Remove old cache files"""
        if max_age is None:
            max_age = self.ttl
        
        now = time.time()
        for cache_file in self.cache_dir.glob("*.json"):
            if now - cache_file.stat().st_mtime > max_age:
                cache_file.unlink()


class CacheManager:
    """Combined cache manager with memory and disk cache"""
    
    def __init__(self, settings):
        """Initialize cache manager"""
        self.memory_cache = LRUCache(
            max_size=getattr(settings, 'cache_max_size', 100),
            ttl=getattr(settings, 'cache_ttl', 3600)
        )
        self.file_cache = FileCache(
            cache_dir=getattr(settings, 'cache_dir', Path('./cache')),
            ttl=getattr(settings, 'cache_ttl', 3600)
        )
    
    def get(self, file_path: str) -> Optional[Any]:
        """Get from cache (memory first, then disk)"""
        # Check memory cache
        cached = self.memory_cache.get(file_path)
        if cached:
            return cached
        
        # Check file cache
        cached = self.file_cache.get(file_path)
        if cached:
            # Store in memory for next time
            self.memory_cache.set(file_path, cached)
            return cached
        
        return None
    
    def set(self, file_path: str, data: Any):
        """Set in both caches"""
        self.memory_cache.set(file_path, data)
        self.file_cache.set(file_path, data)
    
    def clear(self):
        """Clear all caches"""
        self.memory_cache.clear()
        self.file_cache.clear()