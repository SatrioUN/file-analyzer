"""
Utilities module initialization
"""

from .logger import setup_logger, get_logger, logger
from .colors import Color, colorize, gradient, ProgressBar, risk_color
from .cache import LRUCache, FileCache, CacheManager
from .helpers import safe_read_file, get_file_extension, format_size, is_text_file

__all__ = [
    # Logger
    'setup_logger',
    'get_logger',
    'logger',
    
    # Colors
    'Color',
    'colorize',
    'gradient',
    'ProgressBar',
    'risk_color',
    
    # Cache
    'LRUCache',
    'FileCache',
    'CacheManager',
    
    # Helpers
    'safe_read_file',
    'get_file_extension',
    'format_size',
    'is_text_file'
]