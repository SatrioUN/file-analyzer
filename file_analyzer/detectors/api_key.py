"""
API Key detector with entropy analysis
"""

import math
from typing import List, Dict, Any, Optional
from .base import BaseDetector


class ApiKeyDetector(BaseDetector):
    """Detects API keys and tokens"""
    
    def __init__(self):
        super().__init__(
            name="API_KEY",
            risk_weight=25,
            description="API key or token detected"
        )
        
        self.compile_patterns([
            r'\b[A-Za-z0-9]{32,40}\b',  # 32-40 alphanumeric chars
            r'\b(?:sk|pk)_[A-Za-z0-9]{24,}\b',  # Stripe-like keys
            r'\b(?:gh[ps]_[A-Za-z0-9]{36})\b'  # GitHub tokens
        ])
        
        self.min_entropy = 4.0
    
    def detect(self, content: str, context: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """Detect API keys with entropy validation"""
        matches = self.find_matches(content)
        
        if not matches:
            return []
        
        # Validate with entropy check
        valid_matches = []
        for match in matches:
            if self._has_high_entropy(match):
                valid_matches.append(match)
        
        if valid_matches:
            return [self.create_finding(valid_matches)]
        
        return []
    
    def _has_high_entropy(self, text: str) -> bool:
        """Check if text has high entropy (characteristic of API keys)"""
        if not text:
            return False
        
        # Must have mixed case and digits
        has_upper = any(c.isupper() for c in text)
        has_lower = any(c.islower() for c in text)
        has_digit = any(c.isdigit() for c in text)
        
        if not (has_upper and has_lower and has_digit):
            return False
        
        # Calculate entropy
        freq = {}
        for c in text:
            freq[c] = freq.get(c, 0) + 1
        
        entropy = 0
        length = len(text)
        
        for count in freq.values():
            p = count / length
            if p > 0:
                entropy -= p * math.log2(p)
        
        return entropy >= self.min_entropy