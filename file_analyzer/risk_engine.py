from typing import Dict, List, Tuple, Any, Optional
from collections import Counter

WEIGHTS = {
    "API_KEY": 25,
    "CREDIT_CARD": 35,
    "PRIVATE_KEY": 45,
    "PASSWORD": 30,
    "AWS_KEY": 40,
    "DATABASE_STRING": 25,
    "JWT_TOKEN": 20,
    "ENCRYPTION_KEY": 50,
    "MD5_HASH": 2,
    "SHA1_HASH": 2,
    "SHA256_HASH": 2,
    "STUDENT_ID": 1  # Very low risk untuk NIM/ID Mahasiswa
}

RISK_THRESHOLDS = [
    (10, "LOW"),
    (30, "MEDIUM"),
    (70, "HIGH"),
    (float('inf'), "CRITICAL")
]

HIGH_ENTROPY = 7.5
VERY_HIGH_ENTROPY = 7.9

def calculate_risk(findings: List[Dict[str, Any]], entropy: float) -> Tuple[int, str]:
    """
    Calculate risk score with better handling of false positives
    """
    score = 0
    is_likely_pdf = entropy > 7.9
    
    # Hitung hanya findings yang relevan (bukan STUDENT_ID untuk skoring tinggi)
    relevant_findings = [f for f in findings if f.get("type") != "STUDENT_ID"]
    
    for finding in relevant_findings:
        finding_type = finding.get("type", "UNKNOWN")
        count = finding.get("count", 0)
        weight = finding.get("risk_weight", WEIGHTS.get(finding_type, 10))
        
        # Untuk hash di PDF, hampir selalu false positive
        if is_likely_pdf and finding_type in ["MD5_HASH", "SHA1_HASH", "SHA256_HASH"]:
            weight = 1
        
        if count > 1:
            score += weight * (1 + 0.2 * (count - 1))
        else:
            score += weight
    
    # Entropy adjustment
    if entropy > VERY_HIGH_ENTROPY:
        if not is_likely_pdf and relevant_findings:
            score += 20
    elif entropy > HIGH_ENTROPY:
        if not is_likely_pdf and relevant_findings:
            score += 10
    
    score = min(score, 999)
    
    # PDF dengan hanya STUDENT_ID = LOW risk
    if is_likely_pdf and all(f.get("type") == "STUDENT_ID" for f in findings):
        score = min(score, 5)
    
    # Determine risk level
    level = "LOW"
    for threshold, risk_level in RISK_THRESHOLDS:
        if score < threshold:
            level = risk_level
            break
    
    return score, level


def get_risk_recommendations(risk_level: str, findings: Optional[List[Dict[str, Any]]] = None) -> List[str]:
    """Get recommendations based on risk level and findings"""
    if findings is None:
        findings = []
    
    # Pisahkan STUDENT_ID dari findings lain
    student_ids = [f for f in findings if f.get("type") == "STUDENT_ID"]
    other_findings = [f for f in findings if f.get("type") != "STUDENT_ID"]
    
    base_recommendations = {
        "LOW": [
            "✅ File appears safe for normal use",
            "No sensitive information detected",
            "No immediate action required"
        ],
        "MEDIUM": [
            "⚠️ Review findings for potential false positives",
            "Verify if detected patterns are actual secrets",
            "Check file source and context"
        ],
        "HIGH": [
            "🔴 Immediate review recommended",
            "Possible sensitive data exposure detected",
            "Verify each finding manually",
            "Check context of detected patterns"
        ],
        "CRITICAL": [
            "🚨 URGENT: High risk file detected",
            "Contains highly sensitive information",
            "Restrict access immediately",
            "Manual verification required"
        ]
    }
    
    recommendations = base_recommendations.get(risk_level, ["Unable to provide recommendations"])
    
    # Tambahkan catatan tentang STUDENT_ID jika ada
    if student_ids:
        recommendations.insert(1, 
            "📚 Detected Student ID numbers - these are low risk and likely part of academic records")
    
    # Tambahkan warning untuk findings serius
    if other_findings and risk_level in ["HIGH", "CRITICAL"]:
        recommendations.insert(1,
            f"🔑 Found {len(other_findings)} potential sensitive items - verify immediately")
    
    return recommendations


def get_risk_color(risk_level: str) -> str:
    """
    Get color code for risk level (for console output)
    
    Args:
        risk_level: The risk level
        
    Returns:
        ANSI color code string
    """
    colors = {
        "LOW": "\033[92m",      # Green
        "MEDIUM": "\033[93m",    # Yellow
        "HIGH": "\033[91m",      # Red
        "CRITICAL": "\033[95m"   # Magenta
    }
    return colors.get(risk_level, "\033[0m")


def format_risk_report(score: int, level: str, findings: List[Dict[str, Any]]) -> str:
    """
    Format a human-readable risk report
    
    Args:
        score: Risk score
        level: Risk level
        findings: List of findings
        
    Returns:
        Formatted report string
    """
    reset_color = "\033[0m"
    color = get_risk_color(level)
    
    report = []
    report.append(f"\n{'='*50}")
    report.append(f"RISK ASSESSMENT REPORT")
    report.append(f"{'='*50}")
    report.append(f"Risk Score: {color}{score}{reset_color}")
    report.append(f"Risk Level: {color}{level}{reset_color}")
    report.append(f"Findings: {len(findings)}")
    
    if findings:
        report.append(f"\n{'='*50}")
        report.append("DETAILED FINDINGS:")
        report.append(f"{'='*50}")
        
        for finding in findings:
            finding_type = finding.get("type", "UNKNOWN")
            count = finding.get("count", 0)
            examples = finding.get("examples", [])
            description = finding.get("description", "")
            
            report.append(f"\n📌 {finding_type}: {count} occurrence(s)")
            if description:
                report.append(f"   ℹ️ {description}")
            if examples:
                report.append("   Examples:")
                for ex in examples[:2]:  # Show max 2 examples
                    report.append(f"     • {ex}")
    
    report.append(f"\n{'='*50}")
    report.append("RECOMMENDATIONS:")
    report.append(f"{'='*50}")
    
    recommendations = get_risk_recommendations(level, findings)
    for rec in recommendations:
        report.append(f"  • {rec}")
    
    report.append(f"{'='*50}\n")
    
    return "\n".join(report)


def summarize_findings(findings: List[Dict[str, Any]]) -> Dict[str, int]:
    """
    Summarize findings by type
    
    Args:
        findings: List of findings
        
    Returns:
        Dictionary with finding types and counts
    """
    summary = {}
    for finding in findings:
        finding_type = finding.get("type", "UNKNOWN")
        count = finding.get("count", 0)
        summary[finding_type] = summary.get(finding_type, 0) + count
    return summary