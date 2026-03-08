"""
Hashing module
"""

import hashlib
from typing import Dict, Any

from ..utils.logger import logger
from ..config.settings import Settings


class HashAnalyzer:
    """Calculates file hashes"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.logger = logger
    
    def analyze(self, file_path: str) -> Dict[str, Any]:
        """Calculate file hashes"""
        try:
            sha256 = self._calculate_sha256(file_path)
            return {
                "sha256": sha256,
                "module": "HashAnalyzer"
            }
        except Exception as e:
            self.logger.error(f"Hash calculation failed: {e}")
            return {"sha256": None, "error": str(e)}
    
    def _calculate_sha256(self, file_path: str) -> str:
        """Calculate SHA-256 hash"""
        sha256 = hashlib.sha256()
        chunk_size = 8192
        
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(chunk_size), b""):
                sha256.update(chunk)
        
        return sha256.hexdigest()