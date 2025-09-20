"""
Medicine Search Package

A comprehensive medicine information system that combines:
- RxNorm API for authoritative drug data from NIH/NLM
- Hack Club AI for intelligent search and result interpretation

This package provides easy-to-use functions for searching and retrieving
detailed medicine information including dosage, classification, and more.
"""

from .medicine_search import (
    MedicineSearch,
    MedicineInfo,
    MedicineSearchError,
    search_medicine,
    get_formatted_results
)

__version__ = "1.0.0"
__author__ = "Medicine Search System"

__all__ = [
    "MedicineSearch",
    "MedicineInfo",
    "MedicineSearchError",
    "search_medicine",
    "get_formatted_results"
]
