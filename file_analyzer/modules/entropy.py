"""
Entropy analysis module
"""

import math
import os
from typing import Dict, Any
from collections import Counter

from ..utils.logger import logger
from ..config.settings import Settings


class EntropyAnalyzer:
    """Analyzes file entropy"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.logger = logger
    
    def analyze(self, file_path: str) -> Dict[str, Any]:
        """Analyze file entropy"""
        try:
            entropy = self._calculate_file_entropy(file_path)
            return {
                "entropy": entropy,
                "module": "EntropyAnalyzer"
            }
        except Exception as e:
            self.logger.error(f"Entropy analysis failed: {e}")
            return {"entropy": 0, "error": str(e)}
    
    def _calculate_file_entropy(self, file_path: str) -> float:
        """Calculate Shannon entropy of file"""
        file_size = os.path.getsize(file_path)
        
        if file_size < 10 * 1024 * 1024:  # < 10 MB
            with open(file_path, "rb") as f:
                data = f.read()
            return self._calculate_entropy(data)
        
        # Sample large files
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
        """Sample large file for entropy"""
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