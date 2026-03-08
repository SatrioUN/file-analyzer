#!/usr/bin/env python3
"""
Main entry point for running as module
python -m file_analyzer -f file.pdf
"""

import sys
import os
from pathlib import Path

# Add parent directory to path
parent_dir = str(Path(__file__).parent.parent)
sys.path.insert(0, parent_dir)

# Import main from the root main.py
try:
    # Try to import from root main.py
    sys.path.insert(0, parent_dir)
    from main import main
except ImportError:
    # If that fails, create a simple main function
    def main():
        print("Error: Could not find main.py in root directory")
        print("Please run: python main.py instead")
        sys.exit(1)

if __name__ == "__main__":
    main()