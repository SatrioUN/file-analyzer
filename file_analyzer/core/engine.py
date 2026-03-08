"""
Core analysis engine - Heart of the application
"""

import asyncio
import time
from pathlib import Path
from typing import Dict, Any, List, Optional
from concurrent.futures import ThreadPoolExecutor

from ..utils.logger import logger
from ..utils.colors import Color
from ..utils.cache import CacheManager
from ..config.settings import Settings
from ..modules.entropy import EntropyAnalyzer
from ..modules.hashing import HashAnalyzer
from ..modules.patterns import PatternAnalyzer
from ..modules.binary import BinaryAnalyzer
from ..detectors import get_all_detectors


class AnalysisEngine:
    """Main analysis engine - coordinates all analysis modules"""
    
    def __init__(self, settings: Settings):
        self.settings = settings
        self.cache = CacheManager(settings) if settings.use_cache else None
        
        # Initialize detectors
        detectors = get_all_detectors()
        
        # Initialize modules
        self.entropy_analyzer = EntropyAnalyzer(settings)
        self.hash_analyzer = HashAnalyzer(settings)
        self.pattern_analyzer = PatternAnalyzer(settings, detectors)
        self.binary_analyzer = BinaryAnalyzer(settings)
        
        # Connect binary analyzer to pattern analyzer
        self.binary_analyzer.set_pattern_analyzer(self.pattern_analyzer)
        
        self.modules = [
            self.entropy_analyzer,
            self.hash_analyzer,
            self.pattern_analyzer,
            self.binary_analyzer
        ]
        
        logger.debug(f"AnalysisEngine initialized with {len(self.modules)} modules")
    
    async def analyze(self, file_path: str) -> Dict[str, Any]:
        """
        Analyze a single file
        
        Args:
            file_path: Path to file
            
        Returns:
            Analysis result dictionary
        """
        start_time = time.time()
        path = Path(file_path)
        
        # Check cache
        if self.cache:
            cached = self.cache.get(file_path)
            if cached:
                logger.debug(f"Cache hit for {file_path}")
                return cached
        
        # Validate file
        if not path.exists():
            raise FileNotFoundError(f"File not found: {file_path}")
        
        if not path.is_file():
            raise ValueError(f"Not a file: {file_path}")
        
        # Basic info
        result = {
            "file": str(path.absolute()),
            "name": path.name,
            "size": path.stat().st_size,
            "extension": path.suffix.lower(),
            "timestamp": time.time(),
            "findings": [],
            "modules": {}
        }
        
        # Run modules in parallel
        with ThreadPoolExecutor(max_workers=self.settings.threads) as executor:
            loop = asyncio.get_event_loop()
            tasks = []
            
            for module in self.modules:
                if self.settings.binary_mode and module.__class__.__name__ != "BinaryAnalyzer":
                    continue
                
                tasks.append(
                    loop.run_in_executor(
                        executor, module.analyze, file_path
                    )
                )
            
            # Wait for all modules to complete
            module_results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # Process results
            for module, module_result in zip(self.modules, module_results):
                if isinstance(module_result, Exception):
                    logger.error(f"Module {module.__class__.__name__} failed: {module_result}")
                    result["modules"][module.__class__.__name__] = {"error": str(module_result)}
                else:
                    result["modules"][module.__class__.__name__] = module_result
                    
                    # Add findings
                    if "findings" in module_result:
                        result["findings"].extend(module_result["findings"])
        
        # Calculate risk
        result["risk_score"] = self._calculate_risk(result["findings"])
        result["risk_level"] = self._get_risk_level(result["risk_score"])
        
        # Add metadata
        result["analysis_time"] = time.time() - start_time
        result["deep_scan"] = self.settings.deep_scan
        
        # Cache result
        if self.cache:
            self.cache.set(file_path, result)
        
        return result
    
    def _calculate_risk(self, findings: List[Dict[str, Any]]) -> int:
        """Calculate overall risk score"""
        score = 0
        
        for finding in findings:
            weight = finding.get("risk_weight", 5)
            count = finding.get("count", 1)
            
            # Apply logarithmic scaling for multiple findings
            if count > 1:
                score += weight * (1 + 0.3 * (count - 1) ** 0.5)
            else:
                score += weight
        
        return min(int(score), 999)
    
    def _get_risk_level(self, score: int) -> str:
        """Convert score to risk level"""
        if score >= 100:
            return "CRITICAL"
        elif score >= 70:
            return "HIGH"
        elif score >= 30:
            return "MEDIUM"
        else:
            return "LOW"