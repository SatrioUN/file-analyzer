import math
import os
from typing import Dict


def calculate_entropy(data: bytes, chunk_size: int = 8192) -> float:
    """
    Calculate Shannon entropy of binary data.
    
    Args:
        data: Bytes to analyze
        chunk_size: Not used directly but kept for compatibility
        
    Returns:
        Entropy value between 0 and 8
    """
    if not data:
        return 0.0

    freq: Dict[int, int] = {}
    length = len(data)

    # Count frequency of each byte
    for byte in data:
        freq[byte] = freq.get(byte, 0) + 1

    # Calculate entropy
    entropy = 0.0
    for count in freq.values():
        p = count / length
        if p > 0:  # Avoid log2(0)
            entropy -= p * math.log2(p)

    return min(entropy, 8.0)  # Cap at 8.0 (max entropy for bytes)


def file_entropy(file_path: str, chunk_size: int = 8192) -> float:
    """
    Calculate entropy of a file.
    
    Args:
        file_path: Path to the file
        chunk_size: Size of chunks to read (for large files)
        
    Returns:
        Entropy value between 0 and 8
    """
    file_size = os.path.getsize(file_path)
    
    # For small files, read entire file
    if file_size < 10 * 1024 * 1024:  # 10 MB
        with open(file_path, "rb") as f:
            data = f.read()
        return calculate_entropy(data)
    
    # For large files, sample chunks
    total_entropy = 0.0
    chunks_read = 0
    
    with open(file_path, "rb") as f:
        # Read first chunk
        data = f.read(chunk_size)
        if data:
            total_entropy += calculate_entropy(data)
            chunks_read += 1
        
        # Read middle chunk
        if file_size > chunk_size * 2:
            f.seek(file_size // 2)
            data = f.read(chunk_size)
            if data:
                total_entropy += calculate_entropy(data)
                chunks_read += 1
        
        # Read last chunk
        if file_size > chunk_size:
            f.seek(max(0, file_size - chunk_size))
            data = f.read(chunk_size)
            if data:
                total_entropy += calculate_entropy(data)
                chunks_read += 1
    
    return total_entropy / chunks_read if chunks_read > 0 else 0.0