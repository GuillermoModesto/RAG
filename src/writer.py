"""Saving pydantic models as JSON files."""

from pathlib import Path

from pydantic import BaseModel


def save_model(model: BaseModel, path: Path) -> None:
    """Write any pydantic model to `path` as indented JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(model.model_dump_json(indent=2))
