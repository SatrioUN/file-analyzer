"""
Credit card number detector with Luhn validation
"""

from typing import List, Dict, Any, Optional
from .base import BaseDetector


class CreditCardDetector(BaseDetector):
    """Detects and validates credit card numbers"""
    
    def __init__(self):
        super().__init__(
            name="CREDIT_CARD",
            risk_weight=35,
            description="Credit card number detected"
        )
        
        # Credit card patterns
        self.compile_patterns([
            r'\b4[0-9]{12}(?:[0-9]{3})?\b',  # Visa
            r'\b5[1-5][0-9]{14}\b',          # Mastercard
            r'\b3[47][0-9]{13}\b',           # Amex
            r'\b6(?:011|5[0-9]{2})[0-9]{12}\b'  # Discover
        ])
    
    def detect(self, content: str, context: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """Detect credit card numbers with Luhn validation"""
        matches = self.find_matches(content)
        
        if not matches:
            return []
        
        # Validate with Luhn algorithm
        valid_matches = []
        for match in matches:
            if self._validate_luhn(match):
                valid_matches.append(match)
        
        if valid_matches:
            return [self.create_finding(valid_matches)]
        
        return []
    
    def _validate_luhn(self, card_number: str) -> bool:
        """Luhn algorithm validation"""
        # Remove non-digits
        digits = ''.join(filter(str.isdigit, card_number))
        
        if len(digits) < 13 or len(digits) > 16:
            return False
        
        try:
            total = 0
            reverse_digits = [int(d) for d in digits][::-1]
            
            for i, digit in enumerate(reverse_digits):
                if i % 2 == 1:
                    digit *= 2
                    if digit > 9:
                        digit -= 9
                total += digit
            
            return total % 10 == 0
        except:
            return False