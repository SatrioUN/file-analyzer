"""
Detectors module - All detectors are registered here
"""

from .credit_card import CreditCardDetector
from .student_id import StudentIdDetector
from .api_key import ApiKeyDetector
from .private_key import PrivateKeyDetector


def get_all_detectors():
    """Get all available detectors"""
    return [
        CreditCardDetector(),
        StudentIdDetector(),
        ApiKeyDetector(),
        PrivateKeyDetector()
    ]


def get_detector(name: str):
    """Get detector by name"""
    detectors = {d.name: d for d in get_all_detectors()}
    return detectors.get(name.upper())


__all__ = [
    'CreditCardDetector',
    'StudentIdDetector', 
    'ApiKeyDetector',
    'PrivateKeyDetector',
    'get_all_detectors',
    'get_detector'
]