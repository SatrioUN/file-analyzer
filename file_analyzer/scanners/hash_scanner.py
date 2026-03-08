"""Hash calculation scanner"""

import hashlib
from typing import Dict, Any

from ..utils.logger import get_logger
from ..config.settings import Settings

class HashScanner:
    """Scanner for calculating file hashes"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.logger = get_logger(__name__)
    
    def scan(self, file_path: str) -> Dict[str, Any]:
        """
        Calculate file hashes
        
        Args:
            file_path: Path to file
            
        Returns:
            Dictionary with hash values
        """
        try:
            sha256_hash = self._calculate_sha256(file_path)
            return {
                "sha256": sha256_hash,
                "scanner": "HashScanner"
            }
        except Exception as e:
            self.logger.error(f"Hash calculation failed: {e}")
            return {"sha256": None, "error": str(e)}
    
    def _calculate_sha256(self, file_path: str) -> str:
        """Calculate SHA-256 hash of file"""
        sha256 = hashlib.sha256()
        chunk_size = 8192
        
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(chunk_size), b""):
                sha256.update(chunk)
        
        return sha256.hexdigest()