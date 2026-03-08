"""
Base detector class - All detectors must inherit from this
"""

import re
from abc import ABC, abstractmethod
from typing import List, Dict, Any, Optional

from ..utils.logger import logger


class BaseDetector(ABC):
    """Abstract base class for all detectors"""
    
    def __init__(self, name: str, risk_weight: int, description: str = ""):
        self.name = name
        self.risk_weight = risk_weight
        self.description = description
        self.patterns = []
        self.compiled_patterns = []
    
    @abstractmethod
    def detect(self, content: str, context: Optional[Dict] = None) -> List[Dict[str, Any]]:
        """
        Detect patterns in content
        
        Args:
            content: Text content to analyze
            context: Optional context information
            
        Returns:
            List of findings
        """
        pass
    
    def compile_patterns(self, patterns: List[str]):
        """Compile regex patterns for performance"""
        self.patterns = patterns
        self.compiled_patterns = [re.compile(p, re.MULTILINE) for p in patterns]
    
    def find_matches(self, content: str) -> List[str]:
        """Find all matches using compiled patterns"""
        matches = []
        
        for pattern in self.compiled_patterns:
            found = pattern.findall(content)
            if found:
                # Handle different match types
                if found and isinstance(found[0], tuple):
                    # Handle groups
                    for match_tuple in found:
                        for match in match_tuple:
                            if match and isinstance(match, str):
                                matches.append(match.strip())
                else:
                    # Handle simple matches
                    for match in found:
                        if match and isinstance(match, str):
                            matches.append(match.strip())
        
        # Remove duplicates while preserving order
        seen = set()
        unique_matches = []
        for match in matches:
            if match not in seen:
                seen.add(match)
                unique_matches.append(match)
        
        return unique_matches
    
    def validate_match(self, match: str, context: str = "") -> bool:
        """
        Validate if match is a true positive
        
        Override this method in child classes
        """
        return True
    
    def create_finding(self, matches: List[str], count: int = None) -> Dict[str, Any]:
        """Create a finding dictionary"""
        if count is None:
            count = len(matches)
        
        finding = {
            "type": self.name,
            "count": count,
            "risk_weight": self.risk_weight,
            "examples": matches[:3]  # First 3 examples
        }
        
        if self.description:
            finding["description"] = self.description
        
        return finding