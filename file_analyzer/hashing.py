import hashlib
from typing import Optional


def sha256_file(file_path: str, chunk_size: int = 8192) -> str:
    """
    Calculate SHA-256 hash of a file.
    
    Args:
        file_path: Path to the file
        chunk_size: Size of chunks to read (default: 8KB)
        
    Returns:
        Hexadecimal SHA-256 hash
    """
    sha256 = hashlib.sha256()
    
    try:
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(chunk_size), b""):
                sha256.update(chunk)
    except IOError as e:
        raise IOError(f"Error reading file for hashing: {e}")
    
    return sha256.hexdigest()


def sha256_quick(file_path: str) -> Optional[str]:
    """
    Quick SHA-256 hash by sampling the file.
    Useful for very large files where full hash is too slow.
    
    Args:
        file_path: Path to the file
        
    Returns:
        Hexadecimal SHA-256 hash or None if file can't be read
    """
    try:
        sha256 = hashlib.sha256()
        file_size = os.path.getsize(file_path)
        
        with open(file_path, "rb") as f:
            # Hash first 1MB
            data = f.read(1024 * 1024)
            sha256.update(data)
            
            # If file is larger, hash middle 1MB
            if file_size > 2 * 1024 * 1024:
                f.seek(file_size // 2)
                data = f.read(1024 * 1024)
                sha256.update(data)
            
            # Hash last 1MB
            if file_size > 1024 * 1024:
                f.seek(max(0, file_size - 1024 * 1024))
                data = f.read(1024 * 1024)
                sha256.update(data)
        
        return sha256.hexdigest()
    except Exception:
        return None