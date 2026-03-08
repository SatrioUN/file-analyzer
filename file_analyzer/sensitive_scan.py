import re
import os
from typing import List, Dict, Any, Set, Optional
from pathlib import Path
from collections import Counter

# Semua fungsi helper
def is_all_hex(s: str) -> bool:
    """Check if string contains only hexadecimal characters"""
    return all(c in '0123456789abcdefABCDEF' for c in s)

def is_common_word(s: str) -> bool:
    """Check if string is a common word (false positive)"""
    COMMON_WORDS = {
        'password', 'passwd', 'pwd', 'secret', 'key', 'token', 'admin',
        'user', 'username', 'login', 'email', 'name', 'string', 'value',
        'default', 'example', 'sample', 'test', 'dummy', 'placeholder',
        'null', 'true', 'false', 'none', 'yes', 'no', 'on', 'off',
        'color', 'colour', 'size', 'width', 'height', 'length', 'count'
    }
    return s.lower() in COMMON_WORDS

def validate_luhn(card_number: str) -> bool:
    """
    Validate credit card number using Luhn algorithm
    """
    # Hapus semua non-digit
    digits = ''.join(filter(str.isdigit, card_number))
    
    # Cek panjang (kartu kredit biasanya 13-16 digit)
    if len(digits) < 13 or len(digits) > 16:
        return False
    
    # Cek apakah semua digit
    if not digits.isdigit():
        return False
    
    # Cek pola umum kartu kredit
    first_digit = digits[0]
    first_two = int(digits[:2]) if len(digits) >= 2 else 0
    first_four = int(digits[:4]) if len(digits) >= 4 else 0
    
    valid_prefix = (
        first_digit == '4' or  # Visa
        (51 <= first_two <= 55) or  # Mastercard
        first_two in (34, 37) or  # Amex
        first_four == 6011 or first_two == 65 or 644 <= first_four <= 649  # Discover
    )
    
    if not valid_prefix:
        return False
    
    # Luhn algorithm
    try:
        total = 0
        reverse_digits = [int(d) for d in digits][::-1]
        
        for i, digit in enumerate(reverse_digits):
            if i % 2 == 1:
                digit *= 2
                if digit > 9:
                    digit -= 9
            total += digit
        
        return total % 10 == 0
    except:
        return False

def is_likely_pdf_content(s: str) -> bool:
    """Check if string is likely PDF metadata/content"""
    pdf_indicators = [
        '/Type', '/Page', '/Font', '/PDF', '/CreationDate',
        '/ModDate', '/Producer', '/Creator', '/Author',
        '/Title', '/Subject', '/Keywords', 'xref', 'trailer',
        'startxref', '%%EOF', '/Resources', '/MediaBox',
        '/ID', '/UUID', '/XObject', '/ProcSet', '/ExtGState'
    ]
    return any(indicator in s for indicator in pdf_indicators)

def is_likely_nim_or_id(s: str) -> bool:
    """
    Deteksi NIM (Nomor Induk Mahasiswa) atau ID number
    """
    digits = ''.join(filter(str.isdigit, s))
    
    if len(digits) < 8 or len(digits) > 15:
        return False
    
    # Cek pola NIM Indonesia
    if digits.startswith(('20', '19', '21')):  # Tahun masuk
        return True
    
    # Cek pola yang terlalu berulang
    digit_counter = Counter(digits)
    most_common = digit_counter.most_common(1)
    if most_common and most_common[0][1] > len(digits) * 0.7:
        return True
    
    # Cek pola seperti "00000"
    if all(d == '0' for d in digits[:5]):
        return True
    
    return False

def is_false_positive_credit_card(match: str, context: str = "") -> bool:
    """
    Deteksi false positive untuk credit card
    """
    match_lower = match.lower()
    context_lower = context.lower()
    
    # Cek apakah ini NIM/ID Mahasiswa
    if is_likely_nim_or_id(match):
        return True
    
    # Cek konteks sekitar
    false_positive_context = [
        'nim', 'nrp', 'nip', 'id', 'nomor induk', 'mahasiswa',
        'student', 'registration', 'npm', 'nbi', 'fakultas', 'jurusan',
        'prodi', 'angkatan', 'tahun'
    ]
    
    for fp in false_positive_context:
        if fp in context_lower:
            return True
    
    return False

# Patterns dengan raw strings
PATTERNS = {
    "CREDIT_CARD": {
        "pattern": r'\b(?:\d[ -]*?){13,16}\d\b',
        "validate": lambda s, ctx: (
            validate_luhn(s) and
            not is_false_positive_credit_card(s, ctx) and
            not is_likely_pdf_content(ctx)
        ),
        "risk_weight": 35
    },
    
    "STUDENT_ID": {
        "pattern": r'\b\d{8,15}\b',
        "validate": lambda s, ctx: (
            is_likely_nim_or_id(s) and
            not validate_luhn(s)
        ),
        "risk_weight": 1,
        "description": "Student ID or registration number (low risk)"
    },
    
    "MD5_HASH": {
        "pattern": r"\b[a-fA-F0-9]{32}\b",
        "validate": lambda s, ctx: (
            is_all_hex(s) and 
            len(s) == 32 and
            not is_likely_pdf_content(ctx)
        ),
        "risk_weight": 2
    },
    
    "API_KEY": {
        "pattern": r"[A-Za-z0-9]{32,40}",
        "validate": lambda s, ctx: (
            len(s) >= 32 and 
            not is_all_hex(s) and
            any(c.isalpha() for c in s) and
            any(c.isdigit() for c in s) and
            not is_likely_pdf_content(ctx) and
            not is_likely_nim_or_id(s)
        ),
        "risk_weight": 25
    }
}

def get_context(text: str, match: str, window: int = 100) -> str:
    """Extract context around a match"""
    match_pos = text.find(match)
    if match_pos == -1:
        return ""
    
    start = max(0, match_pos - window)
    end = min(len(text), match_pos + len(match) + window)
    return text[start:end]

def scan_text(content: str) -> List[Dict[str, Any]]:
    """
    Scan text content with enhanced false positive detection
    """
    findings = []
    seen_matches: Set[str] = set()
    
    for name, config in PATTERNS.items():
        try:
            pattern = re.compile(config["pattern"], re.IGNORECASE)
            matches = pattern.findall(content)
            
            if not matches:
                continue
            
            # Handle different match types
            if matches and isinstance(matches[0], tuple):
                matches = [m[0] for m in matches if m[0]]
            
            # Filter and validate matches
            valid_matches = []
            for match in matches:
                match_str = str(match).strip()
                
                # Skip duplicates
                if match_str in seen_matches:
                    continue
                
                # Skip if too short
                if len(match_str) < 8:
                    continue
                
                # Get context
                context = get_context(content, match_str)
                
                # Apply validation
                if config.get("validate", lambda s, ctx: True)(match_str, context):
                    valid_matches.append(match_str)
                    seen_matches.add(match_str)
            
            if valid_matches:
                finding = {
                    "type": name,
                    "count": len(valid_matches),
                    "examples": valid_matches[:3],
                    "risk_weight": config.get("risk_weight", 10)
                }
                
                if "description" in config:
                    finding["description"] = config["description"]
                
                findings.append(finding)
                
        except Exception as e:
            print(f"Error scanning pattern {name}: {e}")
    
    return findings

def scan_binary_file(file_path: str) -> List[Dict[str, Any]]:
    """Scan binary files"""
    try:
        with open(file_path, "rb") as f:
            data = f.read()
        
        # Extract strings
        strings = []
        current = []
        
        for byte in data:
            if 32 <= byte <= 126:  # Printable ASCII
                current.append(chr(byte))
            else:
                if len(current) >= 4:
                    strings.append(''.join(current))
                current = []
        
        if len(current) >= 4:
            strings.append(''.join(current))
        
        # Remove duplicates
        strings = list(set(strings))
        
        # Filter
        filtered_strings = []
        for s in strings:
            if len(s) > 100 and all(c in '0123456789abcdef' for c in s.lower()):
                continue
            if s.startswith('/') and len(s) < 50:
                continue
            if len(s) < 8:
                continue
            filtered_strings.append(s)
        
        if filtered_strings:
            return scan_text('\n'.join(filtered_strings))
        
    except Exception as e:
        print(f"Error scanning binary file: {e}")
    
    return []

def scan_file(file_path: str) -> List[Dict[str, Any]]:
    """Main file scanning function"""
    path = Path(file_path)
    
    if not path.exists() or not os.access(file_path, os.R_OK):
        return []
    
    file_size = path.stat().st_size
    if file_size > 100 * 1024 * 1024:
        return []
    
    try:
        with open(file_path, 'rb') as f:
            header = f.read(1024)
            
            if header.startswith(b'%PDF'):
                return scan_binary_file(file_path)
            
            if b'\x00' in header:
                return scan_binary_file(file_path)
            
            try:
                content = header.decode('utf-8')
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    full_content = f.read()
                return scan_text(full_content)
            except UnicodeDecodeError:
                return scan_binary_file(file_path)
                
    except Exception as e:
        print(f"Error scanning file {file_path}: {e}")
        return []