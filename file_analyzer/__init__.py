"""
File Analyzer - Advanced Security Analysis Tool
Inspired by ParamSpider's architecture
"""

__version__ = "3.0.0"
__author__ = "SatrioUN Security Researcher"
__license__ = "MIT"

from .utils.colors import Color

__banner__ = f"""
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

{Color.GREEN}➤ Author  : SatrioUN Security Researcher
{Color.GREEN}➤ Version : {__version__}
{Color.GREEN}➤ GitHub  : https://github.com/satrioun/file-analyzer
{Color.GREEN}➤ License : {__license__}
{Color.YELLOW}➤ Note    : For educational and security testing purposes only{Color.RESET}
"""

from file_analyzer.core.engine import AnalysisEngine
from file_analyzer.config.settings import Settings

__all__ = [
    "__version__",
    "__author__",
    "__license__",
    "__banner__",
    "AnalysisEngine",
    "Settings"
]