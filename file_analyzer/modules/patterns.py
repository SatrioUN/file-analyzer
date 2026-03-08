"""
Pattern analysis module
"""

from typing import Dict, Any, List

from ..utils.logger import logger
from ..config.settings import Settings


class PatternAnalyzer:
    """Analyzes text patterns"""
    
    def __init__(self, settings: Settings, detectors: List):
        self.settings = settings
        self.detectors = detectors
        self.logger = logger
    
    def analyze(self, file_path: str) -> Dict[str, Any]:
        """Analyze file for patterns"""
        try:
            # Try to read as text
            content = self._read_text_file(file_path)
            if content is None:
                return {"findings": [], "module": "PatternAnalyzer"}
            
            # Run all detectors
            findings = []
            for detector in self.detectors:
                try:
                    detector_findings = detector.detect(content)
                    findings.extend(detector_findings)
                except Exception as e:
                    self.logger.error(f"Detector {detector.name} failed: {e}")
            
            return {
                "findings": findings,
                "module": "PatternAnalyzer"
            }
            
        except Exception as e:
            self.logger.error(f"Pattern analysis failed: {e}")
            return {"findings": [], "error": str(e)}
    
    def _read_text_file(self, file_path: str) -> str:
        """Try to read file as text"""
        try:
            with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
        except:
            return None