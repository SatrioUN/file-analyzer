"""
Student ID detector (low risk, for academic contexts)
"""

from typing import List, Dict, Any, Optional
from collections import Counter
from .base import BaseDetector


class StudentIdDetector(BaseDetector):
    """Detects student ID numbers (low risk)"""
    
    def __init__(self):
        super().__init__(
            name="STUDENT_ID",
            risk_weight=1,
            description="Student ID or registration number (low risk, likely academic)"
        )
        
        self.compile_patterns([
            r'\b\d{8,15}\b'  # 8-15 digit numbers
        ])
    
    def detect(self, content: str, context: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """Detect student IDs"""
        matches = self.find_matches(content)
        
        if not matches:
            return []
        
        # Filter for likely student IDs
        valid_matches = []
        for match in matches:
            if self._is_likely_student_id(match):
                valid_matches.append(match)
        
        if valid_matches:
            return [self.create_finding(valid_matches)]
        
        return []
    
    def _is_likely_student_id(self, number: str) -> bool:
        """Check if number is likely a student ID"""
        # Remove any non-digits just in case
        digits = ''.join(filter(str.isdigit, number))
        
        # Check if starts with year
        if digits.startswith(('20', '19', '21')):
            return True
        
        # Check for repetitive patterns (common in test data)
        counter = Counter(digits)
        most_common = counter.most_common(1)
        if most_common and most_common[0][1] > len(digits) * 0.7:
            return True
        
        return False