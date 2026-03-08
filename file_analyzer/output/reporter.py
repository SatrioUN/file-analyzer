"""
Report generator - Creates BEAUTIFUL HTML reports
"""

import json
import csv
import base64
from pathlib import Path
from datetime import datetime
from typing import List, Dict, Any, Optional


class Reporter:
    """Generates reports in various formats"""
    
    def __init__(self, results: List[Dict[str, Any]], settings):
        self.results = results
        self.settings = settings
        self.timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    def to_json(self) -> str:
        """Convert results to JSON"""
        return json.dumps(self.results, indent=2, default=str)
    
    def to_csv(self) -> str:
        """Convert results to CSV"""
        import io
        output = io.StringIO()
        writer = csv.writer(output)
        
        writer.writerow(["File", "Risk Level", "Risk Score", "Findings", "Size", "Analysis Time"])
        
        for result in self.results:
            writer.writerow([
                result.get("name", ""),
                result.get("risk_level", ""),
                str(result.get("risk_score", 0)),
                str(len(result.get("findings", []))),
                str(result.get("size", 0)),
                f"{result.get('analysis_time', 0):.2f}s"
            ])
        
        return output.getvalue()
    
    def to_text(self) -> str:
        """Convert results to plain text"""
        lines = []
        lines.append("=" * 60)
        lines.append("FILE ANALYZER REPORT")
        lines.append("=" * 60)
        lines.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append(f"Files analyzed: {len(self.results)}")
        lines.append("")
        
        for i, result in enumerate(self.results, 1):
            lines.append(f"[{i}] {result.get('name', 'Unknown')}")
            lines.append(f"    Risk: {result.get('risk_level', 'UNKNOWN')} ({result.get('risk_score', 0)})")
            lines.append(f"    Findings: {len(result.get('findings', []))}")
            lines.append(f"    Time: {result.get('analysis_time', 0):.2f}s")
            lines.append("")
        
        return "\n".join(lines)
    
    def to_html(self) -> str:
        """Generate BEAUTIFUL HTML report with modern design"""
        
        # Hitung statistik
        total_files = len(self.results)
        critical = sum(1 for r in self.results if r.get("risk_level") == "CRITICAL")
        high = sum(1 for r in self.results if r.get("risk_level") == "HIGH")
        medium = sum(1 for r in self.results if r.get("risk_level") == "MEDIUM")
        low = sum(1 for r in self.results if r.get("risk_level") == "LOW")
        
        # Generate file cards
        file_cards = ""
        for i, result in enumerate(self.results, 1):
            file_cards += self._generate_file_card(result, i)
        
        # HTML Template dengan desain modern
        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>File Analyzer Security Report</title>
    <style>
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}

        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 40px 20px;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
        }}

        /* Header */
        .header {{
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            padding: 40px;
            margin-bottom: 30px;
            box-shadow: 0 20px 40px rgba(0,0,0,0.2);
            backdrop-filter: blur(10px);
            animation: slideDown 0.5s ease;
        }}

        .header h1 {{
            font-size: 2.5em;
            color: #333;
            margin-bottom: 10px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .header h1::before {{
            content: "🛡️";
            font-size: 1.2em;
        }}

        .header .timestamp {{
            color: #666;
            font-size: 1.1em;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .header .timestamp::before {{
            content: "⏰";
        }}

        /* Stats Grid */
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 30px;
        }}

        .stat-card {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 10px 30px rgba(102, 126, 234, 0.4);
            transition: transform 0.3s ease;
            animation: fadeInUp 0.5s ease;
        }}

        .stat-card:hover {{
            transform: translateY(-5px);
        }}

        .stat-value {{
            font-size: 3em;
            font-weight: bold;
            margin-bottom: 10px;
        }}

        .stat-label {{
            font-size: 1.1em;
            opacity: 0.9;
        }}

        /* Risk Summary */
        .risk-summary {{
            display: grid;
            grid-template-columns: repeat(4, 1fr);
            gap: 20px;
            margin-bottom: 30px;
        }}

        .risk-badge {{
            padding: 20px;
            border-radius: 12px;
            text-align: center;
            font-weight: bold;
            color: white;
            box-shadow: 0 10px 20px rgba(0,0,0,0.1);
            animation: fadeInUp 0.5s ease;
        }}

        .risk-critical {{ background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); }}
        .risk-high {{ background: linear-gradient(135deg, #ff9a9e 0%, #fad0c4 100%); }}
        .risk-medium {{ background: linear-gradient(135deg, #ffd89b 0%, #ffb88c 100%); }}
        .risk-low {{ background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); }}

        /* File Cards */
        .file-card {{
            background: rgba(255, 255, 255, 0.95);
            border-radius: 15px;
            padding: 25px;
            margin-bottom: 20px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.15);
            transition: all 0.3s ease;
            animation: fadeInUp 0.5s ease;
            border-left: 5px solid transparent;
        }}

        .file-card:hover {{
            transform: translateX(5px);
            box-shadow: 0 15px 40px rgba(0,0,0,0.2);
        }}

        .file-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 20px;
            padding-bottom: 15px;
            border-bottom: 2px solid #f0f0f0;
        }}

        .file-name {{
            display: flex;
            align-items: center;
            gap: 15px;
        }}

        .file-name h3 {{
            font-size: 1.4em;
            color: #333;
        }}

        .file-icon {{
            font-size: 2em;
        }}

        .risk-level {{
            padding: 8px 20px;
            border-radius: 25px;
            font-weight: bold;
            color: white;
            font-size: 0.9em;
        }}

        .file-meta {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
            gap: 15px;
            margin-bottom: 20px;
            background: #f8f9fa;
            padding: 15px;
            border-radius: 10px;
        }}

        .meta-item {{
            display: flex;
            align-items: center;
            gap: 10px;
            color: #555;
        }}

        /* Findings */
        .findings-section {{
            margin-top: 20px;
        }}

        .findings-title {{
            font-size: 1.2em;
            color: #333;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }}

        .finding-item {{
            background: #f8f9fa;
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 10px;
            border-left: 4px solid;
            transition: all 0.3s ease;
        }}

        .finding-item:hover {{
            background: #fff;
            box-shadow: 0 5px 15px rgba(0,0,0,0.1);
        }}

        .finding-critical {{ border-left-color: #f5576c; }}
        .finding-high {{ border-left-color: #ff9a9e; }}
        .finding-medium {{ border-left-color: #ffb88c; }}
        .finding-low {{ border-left-color: #a8edea; }}

        .finding-header {{
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
        }}

        .finding-type {{
            font-weight: bold;
            font-size: 1.1em;
            display: flex;
            align-items: center;
            gap: 8px;
        }}

        .finding-count {{
            background: #e0e0e0;
            padding: 3px 10px;
            border-radius: 15px;
            font-size: 0.9em;
        }}

        .finding-description {{
            color: #666;
            margin-bottom: 10px;
            font-size: 0.95em;
        }}

        .finding-examples {{
            background: #fff;
            border-radius: 8px;
            padding: 10px;
            font-family: 'Courier New', monospace;
            font-size: 0.9em;
            color: #333;
            border: 1px solid #e0e0e0;
            overflow-x: auto;
        }}

        .example-item {{
            padding: 5px 0;
            border-bottom: 1px dashed #e0e0e0;
        }}

        .example-item:last-child {{
            border-bottom: none;
        }}

        /* No Findings */
        .no-findings {{
            text-align: center;
            padding: 40px;
            background: #f8f9fa;
            border-radius: 10px;
            color: #28a745;
            font-size: 1.1em;
        }}

        .no-findings::before {{
            content: "✅ ";
            font-size: 1.2em;
        }}

        /* Footer */
        .footer {{
            text-align: center;
            margin-top: 50px;
            padding: 30px;
            background: rgba(255, 255, 255, 0.95);
            border-radius: 20px;
            color: #666;
            animation: fadeIn 0.5s ease;
        }}

        .footer a {{
            color: #667eea;
            text-decoration: none;
            font-weight: bold;
        }}

        .footer a:hover {{
            text-decoration: underline;
        }}

        /* Animations */
        @keyframes fadeIn {{
            from {{ opacity: 0; }}
            to {{ opacity: 1; }}
        }}

        @keyframes slideDown {{
            from {{
                opacity: 0;
                transform: translateY(-30px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}

        @keyframes fadeInUp {{
            from {{
                opacity: 0;
                transform: translateY(20px);
            }}
            to {{
                opacity: 1;
                transform: translateY(0);
            }}
        }}

        /* Responsive */
        @media (max-width: 768px) {{
            body {{ padding: 20px 10px; }}
            .header h1 {{ font-size: 2em; }}
            .risk-summary {{ grid-template-columns: 1fr; }}
            .file-header {{ flex-direction: column; gap: 15px; }}
        }}

        /* Tooltip */
        .tooltip {{
            position: relative;
            display: inline-block;
        }}

        .tooltip .tooltiptext {{
            visibility: hidden;
            width: 200px;
            background-color: #555;
            color: #fff;
            text-align: center;
            border-radius: 6px;
            padding: 5px;
            position: absolute;
            z-index: 1;
            bottom: 125%;
            left: 50%;
            margin-left: -100px;
            opacity: 0;
            transition: opacity 0.3s;
        }}

        .tooltip:hover .tooltiptext {{
            visibility: visible;
            opacity: 1;
        }}
    </style>
</head>
<body>
    <div class="container">
        <!-- Header -->
        <div class="header">
            <h1>File Analyzer Security Report</h1>
            <div class="timestamp">
                <span>Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</span>
                <span>•</span>
                <span>Version 3.0.0</span>
            </div>
            
            <!-- Stats Grid -->
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">{total_files}</div>
                    <div class="stat-label">Total Files</div>
                </div>
                <div class="stat-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
                    <div class="stat-value">{critical}</div>
                    <div class="stat-label">Critical</div>
                </div>
                <div class="stat-card" style="background: linear-gradient(135deg, #ff9a9e 0%, #fad0c4 100%);">
                    <div class="stat-value">{high}</div>
                    <div class="stat-label">High</div>
                </div>
                <div class="stat-card" style="background: linear-gradient(135deg, #ffd89b 0%, #ffb88c 100%);">
                    <div class="stat-value">{medium}</div>
                    <div class="stat-label">Medium</div>
                </div>
                <div class="stat-card" style="background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);">
                    <div class="stat-value">{low}</div>
                    <div class="stat-label">Low</div>
                </div>
            </div>
        </div>

        <!-- File Analysis Results -->
        <div class="file-results">
            {file_cards}
        </div>

        <!-- Footer -->
        <div class="footer">
            <p>🔒 Generated by <strong>File Analyzer v3.0.0</strong></p>
            <p>Created with ❤️ by <a href="https://github.com/satrioun" target="_blank">SatrioUN Security Researcher</a></p>
            <p style="font-size: 0.9em; margin-top: 15px;">
                For educational and security testing purposes only
            </p>
        </div>
    </div>
</body>
</html>"""
        
        return html
    
    def _generate_file_card(self, result: Dict[str, Any], index: int) -> str:
        """Generate HTML for a single file card"""
        
        risk_level = result.get("risk_level", "UNKNOWN").upper()
        risk_score = result.get("risk_score", 0)
        findings = result.get("findings", [])
        file_name = result.get("name", "Unknown")
        file_size = result.get("size", 0)
        analysis_time = result.get("analysis_time", 0)
        
        # Tentukan icon berdasarkan ekstensi
        ext = result.get("extension", "").lower()
        icon = self._get_file_icon(ext)
        
        # Tentukan warna risk level
        risk_colors = {
            "CRITICAL": "#f5576c",
            "HIGH": "#ff9a9e",
            "MEDIUM": "#ffb88c",
            "LOW": "#a8edea"
        }
        risk_color = risk_colors.get(risk_level, "#667eea")
        
        # Generate findings HTML
        findings_html = ""
        if findings:
            findings_html = '<div class="findings-section">'
            findings_html += '<div class="findings-title">🔍 Detected Findings</div>'
            
            for finding in findings:
                findings_html += self._generate_finding_html(finding)
            
            findings_html += '</div>'
        else:
            findings_html = '<div class="no-findings">No sensitive data detected</div>'
        
        # Format file size
        size_str = self._format_size(file_size)
        
        return f"""
        <div class="file-card" style="border-left-color: {risk_color};">
            <div class="file-header">
                <div class="file-name">
                    <span class="file-icon">{icon}</span>
                    <h3>{file_name}</h3>
                </div>
                <div class="risk-level" style="background: {risk_color};">
                    {risk_level} (Score: {risk_score})
                </div>
            </div>
            
            <div class="file-meta">
                <div class="meta-item">
                    <span>📦</span>
                    <span>Size: {size_str}</span>
                </div>
                <div class="meta-item">
                    <span>⏱️</span>
                    <span>Analysis Time: {analysis_time:.2f}s</span>
                </div>
                <div class="meta-item">
                    <span>📊</span>
                    <span>Findings: {len(findings)}</span>
                </div>
                <div class="meta-item">
                    <span>🔢</span>
                    <span>Risk Score: {risk_score}</span>
                </div>
            </div>
            
            {findings_html}
        </div>
        """
    
    def _generate_finding_html(self, finding: Dict[str, Any]) -> str:
        """Generate HTML for a single finding"""
        
        finding_type = finding.get("type", "UNKNOWN")
        count = finding.get("count", 0)
        description = finding.get("description", "")
        examples = finding.get("examples", [])
        
        # Tentukan kelas CSS berdasarkan risk weight
        risk_weight = finding.get("risk_weight", 0)
        if risk_weight >= 40:
            risk_class = "finding-critical"
        elif risk_weight >= 30:
            risk_class = "finding-high"
        elif risk_weight >= 20:
            risk_class = "finding-medium"
        else:
            risk_class = "finding-low"
        
        # Tentukan icon berdasarkan tipe
        icon = self._get_finding_icon(finding_type)
        
        # Generate examples
        examples_html = ""
        if examples:
            examples_html = '<div class="finding-examples">'
            for example in examples[:3]:  # Max 3 examples
                truncated = example[:50] + "..." if len(example) > 50 else example
                examples_html += f'<div class="example-item">{truncated}</div>'
            examples_html += '</div>'
        
        return f"""
        <div class="finding-item {risk_class}">
            <div class="finding-header">
                <span class="finding-type">
                    {icon} {finding_type}
                </span>
                <span class="finding-count">{count} occurrence(s)</span>
            </div>
            <div class="finding-description">{description}</div>
            {examples_html}
        </div>
        """
    
    def _get_file_icon(self, extension: str) -> str:
        """Get appropriate icon for file type"""
        icons = {
            '.pdf': '📕',
            '.docx': '📘', '.doc': '📘',
            '.xlsx': '📗', '.xls': '📗',
            '.pptx': '📙', '.ppt': '📙',
            '.txt': '📄',
            '.py': '🐍',
            '.js': '📜',
            '.html': '🌐',
            '.css': '🎨',
            '.json': '🔧',
            '.yaml': '⚙️',
            '.xml': '📋',
            '.exe': '⚙️',
            '.dll': '🔧',
            '.pem': '🔐',
            '.key': '🔑',
            '.env': '🔒',
            '.log': '📋',
        }
        return icons.get(extension, '📁')
    
    def _get_finding_icon(self, finding_type: str) -> str:
        """Get appropriate icon for finding type"""
        icons = {
            'CREDIT_CARD': '💳',
            'PRIVATE_KEY': '🔐',
            'API_KEY': '🔑',
            'AWS_KEY': '☁️',
            'PASSWORD': '🔒',
            'STUDENT_ID': '🎓',
            'JWT_TOKEN': '🪙',
            'MD5_HASH': '#️⃣',
            'SHA1_HASH': '#️⃣',
            'SHA256_HASH': '#️⃣',
        }
        return icons.get(finding_type, '⚠️')
    
    def _format_size(self, size_bytes: int) -> str:
        """Format file size to human readable"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.1f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.1f} TB"
    
    def save(self, filename: str, format: str = "json") -> Path:
        """Save report to file"""
        output_path = Path(filename)
        if not output_path.suffix:
            output_path = output_path.with_suffix(f".{format}")
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        content = getattr(self, f"to_{format}")()
        
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return output_path