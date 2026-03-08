"""Pattern-based sensitive data scanner"""

import re
import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from collections import Counter

from ..utils.logger import get_logger
from ..config.settings import Settings
from ..detectors.credit_card import CreditCardDetector
from ..detectors.student_id import StudentIdDetector
from ..detectors.api_key import ApiKeyDetector

class PatternScanner:
    """Scanner for detecting patterns in text files"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.logger = get_logger(__name__)
        
        # Initialize detectors
        self.detectors = [
            CreditCardDetector(settings),
            StudentIdDetector(settings),
            ApiKeyDetector(settings)
        ]
    
    def scan(self, file_path: str) -> Dict[str, Any]:
        """
        Scan file for patterns
        
        Args:
            file_path: Path to file
            
        Returns:
            Dictionary with findings
        """
        try:
            # Try to read as text
            content = self._read_text_file(file_path)
            if content is None:
                return {"findings": [], "scanner": "PatternScanner"}
            
            findings = []
            for detector in self.detectors:
                detector_findings = detector.detect(content)
                findings.extend(detector_findings)
            
            return {
                "findings": findings,
                "scanner": "PatternScanner"
            }
            
        except Exception as e:
            self.logger.error(f"Pattern scanning failed: {e}")
            return {"findings": [], "error": str(e)}
    
    def _read_text_file(self, file_path: str) -> Optional[str]:
        """Try to read file as text"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except:
            return None