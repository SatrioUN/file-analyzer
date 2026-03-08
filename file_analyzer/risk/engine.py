"""
Advanced risk calculation engine
"""

from typing import Dict, List, Tuple, Any, Optional
from dataclasses import dataclass
from collections import defaultdict

from ..config.settings import Settings
from ..utils.logger import get_logger

@dataclass
class RiskFactor:
    """Risk factor definition"""
    name: str
    base_weight: int
    multiplier: float = 1.0
    context_boost: float = 1.0

class RiskEngine:
    """Advanced risk calculation engine"""
    
    def __init__(self, settings: Settings):
        """
        Initialize risk engine
        
        Args:
            settings: Application settings
        """
        self.settings = settings
        self.logger = get_logger(__name__)
        
        # Risk weights (from most to least severe)
        self.weights = {
            # Critical (40-50)
            "PRIVATE_KEY": RiskFactor("PRIVATE_KEY", 45),
            "ENCRYPTION_KEY": RiskFactor("ENCRYPTION_KEY", 45),
            "AWS_KEY": RiskFactor("AWS_KEY", 40),
            
            # High (30-39)
            "CREDIT_CARD": RiskFactor("CREDIT_CARD", 35),
            "PASSWORD": RiskFactor("PASSWORD", 30),
            
            # Medium (20-29)
            "API_KEY": RiskFactor("API_KEY", 25),
            "DATABASE_STRING": RiskFactor("DATABASE_STRING", 25),
            "JWT_TOKEN": RiskFactor("JWT_TOKEN", 20),
            
            # Low (10-19)
            "OAUTH_TOKEN": RiskFactor("OAUTH_TOKEN", 15),
            "AUTH_HEADER": RiskFactor("AUTH_HEADER", 12),
            
            # Very Low (1-9)
            "MD5_HASH": RiskFactor("MD5_HASH", 2),
            "SHA1_HASH": RiskFactor("SHA1_HASH", 2),
            "SHA256_HASH": RiskFactor("SHA256_HASH", 2),
            "STUDENT_ID": RiskFactor("STUDENT_ID", 1, multiplier=0.5),
            
            # Informational (0)
            "FILE_TOO_LARGE": RiskFactor("FILE_TOO_LARGE", 0),
            "SCAN_SKIPPED": RiskFactor("SCAN_SKIPPED", 0)
        }
    
    def calculate_risk(
        self,
        findings: List[Dict[str, Any]],
        entropy: float
    ) -> Tuple[int, str]:
        """
        Calculate comprehensive risk score
        
        Args:
            findings: List of findings
            entropy: File entropy
            
        Returns:
            Tuple of (risk_score, risk_level)
        """
        score = 0
        is_pdf = entropy > self.settings.PDF_ENTROPY_THRESHOLD
        
        # Group findings by type for better analysis
        findings_by_type = defaultdict(list)
        for finding in findings:
            findings_by_type[finding.get("type", "UNKNOWN")].append(finding)
        
        # Calculate base score
        for finding_type, type_findings in findings_by_type.items():
            risk_factor = self.weights.get(finding_type, RiskFactor(finding_type, 5))
            
            # Skip informational findings
            if risk_factor.base_weight == 0:
                continue
            
            # Calculate occurrences with diminishing returns
            total_count = sum(f.get("count", 1) for f in type_findings)
            
            # Apply logarithmic scaling for multiple occurrences
            if total_count > 1:
                multiplier = 1 + (0.3 * (total_count - 1) ** 0.5)
            else:
                multiplier = 1
            
            # Apply context boost
            context_boost = risk_factor.context_boost
            
            # Special handling for PDF files
            if is_pdf and finding_type in ["MD5_HASH", "SHA1_HASH", "SHA256_HASH"]:
                context_boost = 0.1  # Almost zero risk in PDFs
            
            # Calculate weighted score
            finding_score = (
                risk_factor.base_weight *
                multiplier *
                context_boost
            )
            
            score += finding_score
            
            self.logger.debug(
                f"Risk contribution - {finding_type}: {finding_score:.1f} "
                f"(weight={risk_factor.base_weight}, count={total_count})"
            )
        
        # Entropy adjustments
        if entropy > self.settings.VERY_HIGH_ENTROPY:
            if not is_pdf and findings:
                score += 15
        elif entropy > self.settings.HIGH_ENTROPY:
            if not is_pdf and findings:
                score += 5
        
        # Cap score
        score = min(int(score), 999)
        
        # Determine risk level
        level = self._get_risk_level(score, is_pdf, findings)
        
        return score, level
    
    def _get_risk_level(
        self,
        score: int,
        is_pdf: bool,
        findings: List[Dict[str, Any]]
    ) -> str:
        """
        Determine risk level with context
        
        Args:
            score: Risk score
            is_pdf: Whether file is PDF
            findings: List of findings
            
        Returns:
            Risk level string
        """
        # Check for critical findings first
        critical_types = {"PRIVATE_KEY", "ENCRYPTION_KEY", "AWS_KEY"}
        for finding in findings:
            if finding.get("type") in critical_types:
                if finding.get("count", 0) > 0:
                    return "CRITICAL"
        
        # PDF with only low-risk findings
        if is_pdf:
            high_risk_findings = [
                f for f in findings
                if self.weights.get(f.get("type"), RiskFactor("", 0)).base_weight > 10
            ]
            if not high_risk_findings:
                return "LOW"
        
        # Threshold-based levels
        thresholds = self.settings.RISK_THRESHOLDS
        
        if score >= thresholds["CRITICAL"]:
            return "CRITICAL"
        elif score >= thresholds["HIGH"]:
            return "HIGH"
        elif score >= thresholds["MEDIUM"]:
            return "MEDIUM"
        else:
            return "LOW"
    
    def get_recommendations(
        self,
        risk_level: str,
        findings: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Get contextual recommendations
        
        Args:
            risk_level: Calculated risk level
            findings: List of findings
            
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        # Base recommendations by risk level
        if risk_level == "LOW":
            recommendations.extend([
                "✅ File appears safe for normal use",
                "No immediate action required"
            ])
            
            # Add note about detected student IDs if present
            if any(f.get("type") == "STUDENT_ID" for f in findings):
                recommendations.insert(
                    0,
                    "📚 Student ID numbers detected - these are normal in academic contexts"
                )
        
        elif risk_level == "MEDIUM":
            recommendations.extend([
                "⚠️ Review findings for potential false positives",
                "Verify if detected patterns are actual secrets",
                "Check file source and context"
            ])
            
            # Specific recommendations for hash findings
            if any(f.get("type") in ["MD5_HASH", "SHA1_HASH", "SHA256_HASH"] for f in findings):
                recommendations.insert(
                    1,
                    "📝 Hash values detected - likely false positives in documents"
                )
        
        elif risk_level == "HIGH":
            recommendations.extend([
                "🔴 Immediate review recommended",
                "Possible sensitive data exposure detected",
                "Verify each finding manually",
                "Check context of detected patterns"
            ])
        
        elif risk_level == "CRITICAL":
            recommendations.extend([
                "🚨 URGENT: Critical risk detected",
                "Contains highly sensitive information",
                "Restrict access immediately",
                "Manual verification required",
                "Consider secure deletion if not needed"
            ])
        
        # Add technical recommendations based on findings
        if findings:
            recommendations.append("")
            recommendations.append("Technical Details:")
            
            for finding in findings:
                finding_type = finding.get("type")
                count = finding.get("count", 0)
                
                if finding_type in ["CREDIT_CARD"]:
                    recommendations.append(
                        f"  • Found {count} potential credit card number(s) - verify with Luhn algorithm"
                    )
                elif finding_type in ["API_KEY", "AWS_KEY"]:
                    recommendations.append(
                        f"  • Found {count} potential API key(s) - rotate if legitimate"
                    )
                elif finding_type in ["PRIVATE_KEY"]:
                    recommendations.append(
                        f"  • Found private key(s) - these should NEVER be exposed"
                    )
        
        return recommendations

def format_risk_report(
    score: int,
    level: str,
    findings: List[Dict[str, Any]],
    verbose: bool = False
) -> str:
    """
    Format human-readable risk report
    
    Args:
        score: Risk score
        level: Risk level
        findings: List of findings
        verbose: Show detailed information
        
    Returns:
        Formatted report string
    """
    # ANSI color codes
    colors = {
        "LOW": "\033[92m",      # Green
        "MEDIUM": "\033[93m",    # Yellow
        "HIGH": "\033[91m",      # Red
        "CRITICAL": "\033[95m",  # Magenta
        "RESET": "\033[0m",
        "BOLD": "\033[1m",
        "CYAN": "\033[96m"
    }
    
    color = colors.get(level, colors["RESET"])
    
    lines = []
    lines.append(f"\n{colors['BOLD']}{'='*60}{colors['RESET']}")
    lines.append(f"{colors['BOLD']}FILE SECURITY ANALYSIS REPORT{colors['RESET']}")
    lines.append(f"{'='*60}")
    
    # Risk summary
    lines.append(f"\n{colors['BOLD']}RISK ASSESSMENT:{colors['RESET']}")
    lines.append(f"  Score: {color}{score}{colors['RESET']}")
    lines.append(f"  Level: {color}{level}{colors['RESET']}")
    lines.append(f"  Findings: {len(findings)}")
    
    # Detailed findings
    if findings:
        lines.append(f"\n{colors['BOLD']}DETAILED FINDINGS:{colors['RESET']}")
        lines.append(f"{'-'*40}")
        
        for finding in findings:
            finding_type = finding.get("type", "UNKNOWN")
            count = finding.get("count", 0)
            examples = finding.get("examples", [])
            description = finding.get("description", "")
            
            # Color based on risk
            if finding_type in ["PRIVATE_KEY", "ENCRYPTION_KEY", "AWS_KEY"]:
                f_color = colors["CRITICAL"]
            elif finding_type in ["CREDIT_CARD", "PASSWORD"]:
                f_color = colors["HIGH"]
            elif finding_type in ["API_KEY", "DATABASE_STRING"]:
                f_color = colors["MEDIUM"]
            else:
                f_color = colors["CYAN"]
            
            lines.append(f"\n  {f_color}📌 {finding_type}{colors['RESET']}: {count} occurrence(s)")
            
            if description:
                lines.append(f"     ℹ️ {description}")
            
            if verbose and examples:
                lines.append("     Examples:")
                for ex in examples[:2]:
                    # Truncate long examples
                    if len(ex) > 50:
                        ex = ex[:47] + "..."
                    lines.append(f"       • {ex}")
    
    # Recommendations
    lines.append(f"\n{colors['BOLD']}RECOMMENDATIONS:{colors['RESET']}")
    lines.append(f"{'-'*40}")
    
    # This would normally come from the risk engine
    if level == "LOW":
        lines.append("  ✅ File appears safe for normal use")
        lines.append("  No immediate action required")
    elif level == "MEDIUM":
        lines.append("  ⚠️ Review findings for potential false positives")
        lines.append("  Verify if detected patterns are actual secrets")
    elif level == "HIGH":
        lines.append("  🔴 Immediate review recommended")
        lines.append("  Possible sensitive data exposure detected")
    else:
        lines.append("  🚨 URGENT: Critical risk detected")
        lines.append("  Contains highly sensitive information")
    
    lines.append(f"\n{'='*60}\n")
    
    return "\n".join(lines)