"""
Configuration settings
"""

from pathlib import Path
from typing import Optional, List


class Settings:
    """Application settings"""
    
    def __init__(
        self,
        deep_scan: bool = False,
        binary_mode: bool = False,
        entropy_threshold: float = 7.0,
        timeout: int = 300,
        use_cache: bool = True,
        threads: int = 4,
        exclude_patterns: Optional[List[str]] = None,
        min_risk: str = "low"
    ):
        self.deep_scan = deep_scan
        self.binary_mode = binary_mode
        self.entropy_threshold = entropy_threshold
        self.timeout = timeout
        self.use_cache = use_cache
        self.threads = threads
        self.exclude_patterns = exclude_patterns or []
        self.min_risk = min_risk
        
        # Paths
        self.base_dir = Path(__file__).parent.parent.parent
        self.cache_dir = self.base_dir / "cache"
        self.logs_dir = self.base_dir / "logs"
        self.reports_dir = self.base_dir / "reports"
        
        # Cache settings
        self.cache_ttl = 3600  # 1 hour
        self.cache_max_size = 100  # Max items in memory cache
        
        # Create directories
        self.cache_dir.mkdir(parents=True, exist_ok=True)
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        self.reports_dir.mkdir(parents=True, exist_ok=True)