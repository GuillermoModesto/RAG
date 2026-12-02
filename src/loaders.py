"""Read and validate the JSON inputs of the pipeline."""

import json
from pathlib import Path
from typing import Any

from pydantic import ValidationError

from .models import RagDataset, StudentSearchResults


class InputError(Exception):
    """An input file is missing, unreadable or malformed."""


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
    try:
        return RagDataset.model_validate(_read_json(path))
    except ValidationError as e:
        raise InputError(f"{path} is not a valid questions dataset:\n{e}")


def load_search_results(path: Path) -> StudentSearchResults:
    """Load the output of search_dataset (the input of answer_dataset)."""
    try:
        return StudentSearchResults.model_validate(_read_json(path))
    except ValidationError as e:
        raise InputError(f"{path} is not a valid search results file:\n{e}")
