"""Shared access to the CV's single source of truth (data/*.json): models,
validation and a validated loader. See loader.py and models.py."""

from .loader import DATA_DIR, DataError, load, validate_all

__all__ = ["DATA_DIR", "DataError", "load", "validate_all"]
