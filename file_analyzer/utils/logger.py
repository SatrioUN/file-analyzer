"""
Logging utilities with beautiful formatting
"""

import sys
import logging
from pathlib import Path
from typing import Optional
from logging.handlers import RotatingFileHandler

from .colors import Color

# Global logger instance
_logger = None

class CustomFormatter(logging.Formatter):
    """Custom formatter with colors"""
    
    COLORS = {
        logging.DEBUG: Color.GRAY,
        logging.INFO: Color.GREEN,
        logging.WARNING: Color.YELLOW,
        logging.ERROR: Color.RED,
        logging.CRITICAL: Color.BOLD_RED
    }
    
    def format(self, record):
        color = self.COLORS.get(record.levelno, Color.RESET)
        record.levelname = f"{color}{record.levelname}{Color.RESET}"
        return super().format(record)

def setup_logger(
    name: str = "file_analyzer",
    log_file: Optional[Path] = None,
    level: str = "INFO",
    quiet: bool = False,
    verbose: bool = False
) -> logging.Logger:
    """
    Setup logger with console and file handlers
    
    Args:
        name: Logger name
        log_file: Optional log file path
        level: Log level
        quiet: Suppress output
        verbose: Verbose output
        
    Returns:
        Configured logger instance
    """
    global _logger
    
    # Set level based on quiet/verbose
    if quiet:
        level = "ERROR"
    elif verbose:
        level = "DEBUG"
    
    log_level = getattr(logging, level.upper())
    
    # Create logger
    logger = logging.getLogger(name)
    logger.setLevel(log_level)
    logger.handlers.clear()  # Remove existing handlers
    
    # Console handler
    console_handler = logging.StreamHandler(sys.stderr)
    console_handler.setLevel(log_level)
    
    # Formatter
    console_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    console_formatter = CustomFormatter(console_format, datefmt='%H:%M:%S')
    console_handler.setFormatter(console_formatter)
    logger.addHandler(console_handler)
    
    # File handler (if specified)
    if log_file:
        try:
            log_file.parent.mkdir(parents=True, exist_ok=True)
            file_handler = RotatingFileHandler(
                log_file,
                maxBytes=10*1024*1024,  # 10 MB
                backupCount=5
            )
            file_handler.setLevel(log_level)
            file_format = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
            file_formatter = logging.Formatter(file_format, datefmt='%Y-%m-%d %H:%M:%S')
            file_handler.setFormatter(file_formatter)
            logger.addHandler(file_handler)
        except Exception as e:
            logger.error(f"Failed to setup file logging: {e}")
    
    _logger = logger
    return logger

def get_logger(name: str = "file_analyzer") -> logging.Logger:
    """Get the logger instance"""
    global _logger
    if _logger is None:
        _logger = setup_logger(name)
    return _logger

# Create default logger instance
logger = get_logger()