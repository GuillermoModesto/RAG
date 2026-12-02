"""Loading and validation of the JSON files the CLI reads."""

import json
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from .models import RagDataset, StudentSearchResults


class InputError(Exception):
    """Raised when an input file is missing, unreadable, invalid JSON or invalid data."""


def _read_json(path: Path) -> Any:
    """Read a UTF-8 JSON file, turning every failure into an InputError."""
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        raise InputError(f"File not found: {path}")
    except UnicodeDecodeError:
        raise InputError(f"{path} is not a UTF-8 text file")
    except json.JSONDecodeError as e:
        raise InputError(f"Invalid JSON in {path}: {e}")
    except OSError as e:
        raise InputError(f"Could not read {path}: {e}")


def load_dataset(path: Path) -> RagDataset:
    """Load a questions dataset (answered or unanswered)."""
    raw = _read_json(path)
    try:
        return RagDataset.model_validate(raw)
    except ValidationError as e:
        raise InputError(f"Invalid dataset structure in {path}: {e}")


def load_search_results(path: Path) -> StudentSearchResults:
    """Load a StudentSearchResults file (the output of search_dataset)."""
    raw = _read_json(path)
    try:
        return StudentSearchResults.model_validate(raw)
    except ValidationError as e:
        raise InputError(f"Invalid search results structure in {path}: {e}")
