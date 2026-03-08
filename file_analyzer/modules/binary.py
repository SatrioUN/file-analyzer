"""
Binary analysis module
"""

from typing import Dict, Any, List

from ..utils.logger import logger
from ..config.settings import Settings
from .patterns import PatternAnalyzer


class BinaryAnalyzer:
    """Analyzes binary files"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.logger = logger
        self.pattern_analyzer = None
    
    def set_pattern_analyzer(self, pattern_analyzer: PatternAnalyzer):
        """Set pattern analyzer for extracted strings"""
        self.pattern_analyzer = pattern_analyzer
    
    def analyze(self, file_path: str) -> Dict[str, Any]:
        """Analyze binary file"""
        try:
            # Extract strings
            strings = self._extract_strings(file_path)
            
            if not strings or not self.pattern_analyzer:
                return {
                    "findings": [],
                    "strings_extracted": len(strings) if strings else 0,
                    "module": "BinaryAnalyzer"
                }
            
            # Analyze extracted strings
            content = '\n'.join(strings)
            result = self.pattern_analyzer.analyze(content)
            
            return {
                "findings": result.get("findings", []),
                "strings_extracted": len(strings),
                "module": "BinaryAnalyzer"
            }
            
        except Exception as e:
            self.logger.error(f"Binary analysis failed: {e}")
            return {"findings": [], "error": str(e)}
    
    def _extract_strings(self, file_path: str, min_length: int = 4) -> List[str]:
        """Extract ASCII strings from binary"""
        strings = []
        current = []
        
        with open(file_path, "rb") as f:
            data = f.read()
            
            for byte in data:
                if 32 <= byte <= 126:  # Printable ASCII
                    current.append(chr(byte))
                else:
                    if len(current) >= min_length:
                        strings.append(''.join(current))
                    current = []
            
            if len(current) >= min_length:
                strings.append(''.join(current))
        
        # Remove duplicates
        return list(set(strings))