"""Entropy calculation scanner"""

import math
import os
from typing import Dict, Any
from collections import Counter

from ..utils.logger import get_logger
from ..config.settings import Settings

class EntropyScanner:
    """Scanner for calculating file entropy"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.logger = get_logger(__name__)
    
    def scan(self, file_path: str) -> Dict[str, Any]:
        """
        Calculate file entropy
        
        Args:
            file_path: Path to file
            
        Returns:
            Dictionary with entropy value
        """
        try:
            entropy = self._calculate_file_entropy(file_path)
            return {
                "entropy": entropy,
                "scanner": "EntropyScanner"
            }
        except Exception as e:
            self.logger.error(f"Entropy calculation failed: {e}")
            return {"entropy": 0, "error": str(e)}
    
    def _calculate_file_entropy(self, file_path: str) -> float:
        """Calculate Shannon entropy of file"""
        file_size = os.path.getsize(file_path)
        
        # For small files, read entirely
        if file_size < 10 * 1024 * 1024:  # 10 MB
            with open(file_path, "rb") as f:
                data = f.read()
            return self._calculate_entropy(data)
        
        # For large files, sample
        return self._sample_large_file(file_path)
    
    def _calculate_entropy(self, data: bytes) -> float:
        """Calculate entropy of byte data"""
        if not data:
            return 0.0
        
        freq = Counter(data)
        length = len(data)
        
        entropy = 0.0
        for count in freq.values():
            p = count / length
            if p > 0:
                entropy -= p * math.log2(p)
        
        return min(entropy, 8.0)
    
    def _sample_large_file(self, file_path: str) -> float:
        """Sample large file for entropy calculation"""
        chunk_size = 1024 * 1024  # 1 MB
        file_size = os.path.getsize(file_path)
        
        entropies = []
        
        with open(file_path, "rb") as f:
            # First chunk
            data = f.read(chunk_size)
            if data:
                entropies.append(self._calculate_entropy(data))
            
            # Middle chunk
            if file_size > chunk_size * 2:
                f.seek(file_size // 2)
                data = f.read(chunk_size)
                if data:
                    entropies.append(self._calculate_entropy(data))
            
            # Last chunk
            if file_size > chunk_size:
                f.seek(max(0, file_size - chunk_size))
                data = f.read(chunk_size)
                if data:
                    entropies.append(self._calculate_entropy(data))
        
        return sum(entropies) / len(entropies) if entropies else 0.0