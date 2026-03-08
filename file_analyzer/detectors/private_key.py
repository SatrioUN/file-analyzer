"""
Private key detector
"""

import re
from typing import List, Dict, Any, Optional
from .base import BaseDetector


class PrivateKeyDetector(BaseDetector):
    """Detects private keys and certificates"""
    
    def __init__(self):
        super().__init__(
            name="PRIVATE_KEY",
            risk_weight=45,
            description="Private key or certificate detected (HIGH RISK)"
        )
        
        self.compile_patterns([
            r'-----BEGIN(?: RSA)? PRIVATE KEY(?: BLOCK)?-----',
            r'-----BEGIN CERTIFICATE-----',
            r'-----BEGIN OPENSSH PRIVATE KEY-----',
            r'-----BEGIN PGP PRIVATE KEY BLOCK-----'
        ])
    
    def detect(self, content: str, context: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """Detect private keys"""
        matches = self.find_matches(content)
        
        if matches:
            # Validate by checking for complete key structure
            valid_matches = []
            for match in matches:
                if self._is_complete_key(content, match):
                    valid_matches.append(match)
            
            if valid_matches:
                return [self.create_finding(valid_matches)]
        
        return []
    
    def _is_complete_key(self, content: str, match: str) -> bool:
        """Check if key appears to be complete"""
        # Look for end marker
        end_markers = [
            '-----END RSA PRIVATE KEY-----',
            '-----END PRIVATE KEY-----',
            '-----END CERTIFICATE-----',
            '-----END OPENSSH PRIVATE KEY-----'
        ]
        
        match_pos = content.find(match)
        if match_pos == -1:
            return False
        
        # Check within 1000 chars after match
        end_section = content[match_pos:match_pos + 1000]
        return any(marker in end_section for marker in end_markers)