"""Binary file scanner"""

from typing import Dict, Any, List

from ..utils.logger import get_logger
from ..config.settings import Settings
from ..scanners.pattern_scanner import PatternScanner

class BinaryScanner:
    """Scanner for binary files"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.logger = get_logger(__name__)
        self.pattern_scanner = PatternScanner(settings)
    
    def scan(self, file_path: str) -> Dict[str, Any]:
        """
        Scan binary file
        
        Args:
            file_path: Path to file
            
        Returns:
            Dictionary with findings
        """
        try:
            # Extract strings from binary
            strings = self._extract_strings(file_path)
            
            if not strings:
                return {"findings": [], "scanner": "BinaryScanner"}
            
            # Scan extracted strings with pattern scanner
            content = '\n'.join(strings)
            result = self.pattern_scanner.scan(content)
            
            return {
                "findings": result.get("findings", []),
                "strings_extracted": len(strings),
                "scanner": "BinaryScanner"
            }
            
        except Exception as e:
            self.logger.error(f"Binary scanning failed: {e}")
            return {"findings": [], "error": str(e)}
    
    def _extract_strings(self, file_path: str, min_length: int = 4) -> List[str]:
        """Extract ASCII strings from binary file"""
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