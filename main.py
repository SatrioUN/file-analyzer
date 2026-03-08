#!/usr/bin/env python3
"""
File Analyzer - Advanced Security Analysis Tool
Author: SatrioUN Security Researcher
Version: 3.0.0
"""

import sys
import argparse
import asyncio
from pathlib import Path
from typing import Optional

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from file_analyzer import __version__, __author__, __license__, __banner__
from file_analyzer.core.engine import AnalysisEngine
from file_analyzer.utils.logger import setup_logger, logger
from file_analyzer.utils.colors import Color
from file_analyzer.config.settings import Settings
from file_analyzer.output.reporter import Reporter


def parse_arguments():
    """Parse command line arguments like ParamSpider"""
    parser = argparse.ArgumentParser(
        prog="file-analyzer",
        description=f"""
{Color.CYAN}╔══════════════════════════════════════════════════════════╗
{Color.CYAN}║{Color.YELLOW}    ███████╗██╗██╗     ███████╗                     {Color.CYAN}║
{Color.CYAN}║{Color.YELLOW}    ██╔════╝██║██║     ██╔════╝                     {Color.CYAN}║
{Color.CYAN}║{Color.YELLOW}    █████╗  ██║██║     █████╗                       {Color.CYAN}║
{Color.CYAN}║{Color.YELLOW}    ██╔══╝  ██║██║     ██╔══╝                       {Color.CYAN}║
{Color.CYAN}║{Color.YELLOW}    ██║     ██║███████╗███████╗                     {Color.CYAN}║
{Color.CYAN}║{Color.YELLOW}    ╚═╝     ╚═╝╚══════╝╚══════╝                     {Color.CYAN}║
{Color.CYAN}╠══════════════════════════════════════════════════════════╣
{Color.CYAN}║{Color.GREEN}         POWER FULL ANALYZER v{__version__}{Color.CYAN}                       ║
{Color.CYAN}║{Color.WHITE}      Advanced Security Analysis Tool{Color.CYAN}                        ║
{Color.CYAN}║{Color.GRAY}    Inspired by SatrioUN Security Researcher{Color.CYAN}                  ║
{Color.CYAN}╚══════════════════════════════════════════════════════════╝{Color.RESET}

{Color.GREEN}Author  : {__author__}
{Color.GREEN}Version : {__version__}
{Color.GREEN}License : {__license__}
{Color.GREEN}GitHub  : https://github.com/satrioun/file-analyzer
{Color.YELLOW}Note    : For educational and security testing purposes only{Color.RESET}
        """,
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=f"""
{Color.CYAN}══════════════════════════════════════════════════════════{Color.RESET}
{Color.GREEN}EXAMPLES:{Color.RESET}
  {Color.CYAN}python main.py -f secret.pdf{Color.RESET}
  {Color.CYAN}python main.py -f config.py -o report.html{Color.RESET}
  {Color.CYAN}python main.py -d /path/to/directory --recursive{Color.RESET}
  {Color.CYAN}python main.py -f malware.exe --binary --deep{Color.RESET}

{Color.YELLOW}╔══════════════════════════════════════════════════════════╗
║  Created with ❤️  by SatrioUN Security Researcher        ║
║  https://github.com/satrioun                                 ║
╚══════════════════════════════════════════════════════════╝{Color.RESET}
        """
    )

    # Input options
    parser.add_argument(
        "-f", "--file",
        dest="target",
        help="Target file to analyze"
    )
    
    parser.add_argument(
        "-d", "--directory",
        dest="directory",
        help="Directory to scan recursively"
    )
    
    # Analysis options
    parser.add_argument(
        "--deep",
        action="store_true",
        help="Perform deep analysis (slower but more thorough)"
    )
    
    parser.add_argument(
        "--binary",
        action="store_true",
        help="Force binary mode analysis"
    )
    
    parser.add_argument(
        "--entropy",
        type=float,
        default=7.0,
        help="Entropy threshold (default: 7.0)"
    )
    
    # Output options
    parser.add_argument(
        "-o", "--output",
        dest="output",
        help="Save report to file"
    )
    
    parser.add_argument(
        "--format",
        choices=["json", "html", "txt", "csv"],
        default="json",
        help="Output format (default: json)"
    )
    
    parser.add_argument(
        "--quiet",
        action="store_true",
        help="Suppress all output except results"
    )
    
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="Show verbose output"
    )
    
    # Performance options
    parser.add_argument(
        "--timeout",
        type=int,
        default=300,
        help="Analysis timeout in seconds (default: 300)"
    )
    
    parser.add_argument(
        "--no-cache",
        action="store_true",
        help="Disable caching"
    )
    
    parser.add_argument(
        "--threads",
        type=int,
        default=4,
        help="Number of threads for analysis (default: 4)"
    )
    
    # Filter options
    parser.add_argument(
        "--exclude",
        nargs="+",
        help="Exclude patterns (e.g., --exclude md5 sha1)"
    )
    
    parser.add_argument(
        "--min-risk",
        choices=["low", "medium", "high", "critical"],
        default="low",
        help="Minimum risk level to report (default: low)"
    )
    
    # Version
    parser.add_argument(
        "--version",
        action="version",
        version=f"File Analyzer v{__version__} by SatrioUN Security Researcher"
    )

    args = parser.parse_args()
    
    if not args.target and not args.directory:
        parser.print_help()
        print(f"\n{Color.RED}❌ Error: No target specified! Use -f for file or -d for directory.{Color.RESET}")
        sys.exit(1)
    
    return args


async def main():
    """Main async entry point"""
    args = parse_arguments()
    
    # Setup logging
    setup_logger(quiet=args.quiet, verbose=args.verbose)
    
    # Show banner only if not quiet
    if not args.quiet:
        print(__banner__)
    
    try:
        # Initialize settings
        settings = Settings(
            deep_scan=args.deep,
            binary_mode=args.binary,
            entropy_threshold=args.entropy,
            timeout=args.timeout,
            use_cache=not args.no_cache,
            threads=args.threads,
            exclude_patterns=args.exclude,
            min_risk=args.min_risk
        )
        
        # Initialize engine
        engine = AnalysisEngine(settings)
        
        # Prepare targets
        targets = []
        if args.target:
            targets.append(Path(args.target))
        elif args.directory:
            targets = list(Path(args.directory).rglob("*"))
            targets = [t for t in targets if t.is_file()]
            if not args.quiet:
                print(f"\n{Color.GREEN}🔍 Found {len(targets)} files in directory{Color.RESET}")
        
        if not targets:
            print(f"\n{Color.RED}❌ No files to analyze{Color.RESET}")
            return
        
        # Analyze targets
        results = []
        for i, target in enumerate(targets, 1):
            if not args.quiet:
                print(f"\n{Color.CYAN}📁 [{i}/{len(targets)}] Analyzing: {target.name}{Color.RESET}")
            
            try:
                result = await engine.analyze(str(target))
                results.append(result)
                
                # Show quick summary
                risk_level = result.get("risk_level")
                risk_score = result.get("risk_score")
                
                if risk_level == "CRITICAL":
                    print(f"  {Color.MAGENTA}⚠ CRITICAL RISK ({risk_score}){Color.RESET}")
                elif risk_level == "HIGH":
                    print(f"  {Color.RED}⚠ HIGH RISK ({risk_score}){Color.RESET}")
                elif risk_level == "MEDIUM":
                    print(f"  {Color.YELLOW}⚠ MEDIUM RISK ({risk_score}){Color.RESET}")
                else:
                    print(f"  {Color.GREEN}✓ LOW RISK ({risk_score}){Color.RESET}")
                
            except Exception as e:
                logger.error(f"Failed to analyze {target}: {e}")
                if args.verbose:
                    import traceback
                    traceback.print_exc()
        
        # Generate report
        if results:
            reporter = Reporter(results, settings)
            
            if args.output:
                report_file = reporter.save(args.output, format=args.format)
                if not args.quiet:
                    print(f"\n{Color.GREEN}📊 Report saved to: {report_file}{Color.RESET}")
            else:
                # Print to console
                if args.format == "json":
                    print(reporter.to_json())
                elif args.format == "html":
                    print(reporter.to_html())
                elif args.format == "txt":
                    print(reporter.to_text())
                elif args.format == "csv":
                    print(reporter.to_csv())
            
            # Final summary for multiple files
            if not args.quiet and len(results) > 1:
                critical = sum(1 for r in results if r.get("risk_level") == "CRITICAL")
                high = sum(1 for r in results if r.get("risk_level") == "HIGH")
                medium = sum(1 for r in results if r.get("risk_level") == "MEDIUM")
                low = sum(1 for r in results if r.get("risk_level") == "LOW")
                
                print(f"\n{Color.CYAN}════════════════════════════════════════{Color.RESET}")
                print(f"{Color.GREEN}📊 ANALYSIS COMPLETE{Color.RESET}")
                print(f"  Total files: {len(results)}")
                print(f"  {Color.MAGENTA}Critical: {critical}{Color.RESET}")
                print(f"  {Color.RED}High: {high}{Color.RESET}")
                print(f"  {Color.YELLOW}Medium: {medium}{Color.RESET}")
                print(f"  {Color.GREEN}Low: {low}{Color.RESET}")
                print(f"{Color.CYAN}════════════════════════════════════════{Color.RESET}")
        
    except KeyboardInterrupt:
        print(f"\n\n{Color.YELLOW}⚠ Analysis interrupted by user{Color.RESET}")
        sys.exit(130)
    except Exception as e:
        logger.error(f"Fatal error: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())