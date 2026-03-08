"""
Color utilities for beautiful console output
Inspired by ParamSpider's color scheme
"""

import platform
import sys


class Color:
    """ANSI color codes for terminal output"""
    
    # Reset
    RESET = '\033[0m'
    
    # Regular colors
    BLACK = '\033[30m'
    RED = '\033[31m'
    GREEN = '\033[32m'
    YELLOW = '\033[33m'
    BLUE = '\033[34m'
    MAGENTA = '\033[35m'
    CYAN = '\033[36m'
    WHITE = '\033[37m'
    GRAY = '\033[90m'
    
    # Bold colors
    BOLD_BLACK = '\033[1;30m'
    BOLD_RED = '\033[1;31m'
    BOLD_GREEN = '\033[1;32m'
    BOLD_YELLOW = '\033[1;33m'
    BOLD_BLUE = '\033[1;34m'
    BOLD_MAGENTA = '\033[1;35m'
    BOLD_CYAN = '\033[1;36m'
    BOLD_WHITE = '\033[1;37m'
    
    # Background colors
    BG_BLACK = '\033[40m'
    BG_RED = '\033[41m'
    BG_GREEN = '\033[42m'
    BG_YELLOW = '\033[43m'
    BG_BLUE = '\033[44m'
    BG_MAGENTA = '\033[45m'
    BG_CYAN = '\033[46m'
    BG_WHITE = '\033[47m'
    
    # Styles
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    BLINK = '\033[5m'
    REVERSE = '\033[7m'
    HIDDEN = '\033[8m'
    
    @staticmethod
    def disable():
        """Disable all colors (for non-terminal output)"""
        for attr in dir(Color):
            if not attr.startswith('_') and isinstance(getattr(Color, attr), str):
                setattr(Color, attr, '')
    
    @staticmethod
    def supports_color():
        """Check if terminal supports colors"""
        if platform.system() == 'Windows':
            try:
                import ctypes
                kernel32 = ctypes.windll.kernel32
                kernel32.SetConsoleMode(kernel32.GetStdHandle(-11), 7)
                return True
            except:
                return False
        
        return hasattr(sys.stdout, 'isatty') and sys.stdout.isatty()


# Initialize
if not Color.supports_color():
    Color.disable()


def colorize(text: str, color: str, bold: bool = False) -> str:
    """Colorize text with optional bold"""
    if bold:
        return f"{Color.BOLD}{color}{text}{Color.RESET}"
    return f"{color}{text}{Color.RESET}"


def gradient(text: str, colors: list) -> str:
    """Apply gradient effect to text"""
    result = []
    for i, char in enumerate(text):
        color = colors[i % len(colors)]
        result.append(f"{color}{char}")
    result.append(Color.RESET)
    return ''.join(result)


# Risk level colors
RISK_COLORS = {
    "LOW": Color.GREEN,
    "MEDIUM": Color.YELLOW,
    "HIGH": Color.RED,
    "CRITICAL": Color.MAGENTA
}


def risk_color(level: str) -> str:
    """Get color for risk level"""
    return RISK_COLORS.get(level.upper(), Color.WHITE)


# Progress bar
class ProgressBar:
    """Simple progress bar for console"""
    
    def __init__(self, total: int, width: int = 50, prefix: str = ''):
        self.total = total
        self.width = width
        self.prefix = prefix
        self.current = 0
    
    def update(self, step: int = 1):
        """Update progress"""
        self.current += step
        percent = self.current / self.total
        filled = int(self.width * percent)
        bar = Color.GREEN + '█' * filled + Color.GRAY + '█' * (self.width - filled) + Color.RESET
        
        sys.stdout.write(f'\r{self.prefix} |{bar}| {percent:.1%}')
        sys.stdout.flush()
        
        if self.current >= self.total:
            sys.stdout.write('\n')