"""
Helper utility functions
"""

import os
from pathlib import Path
from typing import Optional


def safe_read_file(file_path: str, mode: str = 'r') -> Optional[str]:
    """Safely read file with error handling"""
    try:
        with open(file_path, mode, encoding='utf-8', errors='ignore') as f:
            return f.read()
    except:
        return None


def get_file_extension(file_path: str) -> str:
    """Get file extension in lowercase"""
    return Path(file_path).suffix.lower()


def format_size(size_bytes: int) -> str:
    """Format file size to human readable"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if size_bytes < 1024.0:
            return f"{size_bytes:.1f} {unit}"
        size_bytes /= 1024.0
    return f"{size_bytes:.1f} TB"


def is_text_file(file_path: str, sample_size: int = 1024) -> bool:
    """Check if file is likely a text file"""
    try:
        with open(file_path, 'rb') as f:
            sample = f.read(sample_size)
        
        # Check for null bytes
        if b'\x00' in sample:
            return False
        
        # Try to decode as text
        sample.decode('utf-8')
        return True
    except:
        return False


def truncate_string(text: str, max_length: int = 50) -> str:
    """Truncate string to max length"""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."