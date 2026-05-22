"""Configuration loading and validation for Pac-Man."""

from __future__ import annotations

from dataclasses import dataclass
import json
import re
from pathlib import Path
from typing import Any

from Cheats import Cheats
from src.constants import (
    MAZE_MAX_HEIGHT,
    MAZE_MAX_WIDTH,
    MAZE_MIN_HEIGHT,
    MAZE_MIN_WIDTH,
)


@dataclass
class FieldSpec:
    """Specification for a configuration field."""

    default: Any
    min_value: int | None = None


FIELD_SPECS: dict[str, FieldSpec] = {
    "highscore_file": FieldSpec(default="highscores.json"),
    "lives": FieldSpec(default=3, min_value=1),
    "width": FieldSpec(default=19, min_value=MAZE_MIN_WIDTH),
    "height": FieldSpec(default=21, min_value=MAZE_MIN_HEIGHT),
    "seed": FieldSpec(default=42, min_value=0),
    "pts_pacgum": FieldSpec(default=10, min_value=0),
    "pts_super": FieldSpec(default=50, min_value=0),
    "pts_ghost": FieldSpec(default=200, min_value=0),
    "max_time": FieldSpec(default=90, min_value=1),
}

KNOWN_KEYS = set(FIELD_SPECS.keys())


@dataclass
class Config:
    """Configuration for the Pac-Man game."""

    highscore_file: str = FIELD_SPECS["highscore_file"].default
    lives: int = FIELD_SPECS["lives"].default
    # width: number of maze cells horizontally (default: 19)
    width: int = FIELD_SPECS["width"].default
    # height: number of maze cells vertically (default: 21)
    height: int = FIELD_SPECS["height"].default
    seed: int = FIELD_SPECS["seed"].default
    pts_pacgum: int = FIELD_SPECS["pts_pacgum"].default
    pts_super: int = FIELD_SPECS["pts_super"].default
    pts_ghost: int = FIELD_SPECS["pts_ghost"].default
    max_time: int = FIELD_SPECS["max_time"].default
    cheats: Cheats = Cheats(0)


def strip_comments(raw: str) -> str:
    """Remove #, //, and /* */ comments from raw text."""
    raw = re.sub(r'/\*.*?\*/', '', raw, flags=re.DOTALL)
    lines = []
    for line in raw.splitlines():
        stripped = line.lstrip()
        if stripped.startswith('#') or stripped.startswith('//'):
            continue
        lines.append(line)
    return "\n".join(lines)


def _check_duplicates(pairs: list[tuple[str, Any]]) -> dict:
    """Check for duplicate keys in a list of key-value pairs."""
    seen = {}
    duplicates = []
    for key, value in pairs:
        if key in seen:
            duplicates.append(key)
        seen[key] = value
    if duplicates:
        raise ValueError(f"Duplicate key(s) found in config: {duplicates}")
    return seen


def load_config(config_path: str | Path) -> tuple[Config, list[str]]:
    """Load a config file and return parsed config plus warnings."""
    warnings: list[str] = []
    path = Path(config_path)
    raw_data: dict[str, Any] = {}

    if not path.exists() or not path.is_file():
        warnings.append(f"Config file not found: {path}. Using defaults.")
        return Config(), warnings

    try:
        raw_text = path.read_text(encoding="utf-8")
        parsed = json.loads(
            strip_comments(raw_text), object_pairs_hook=_check_duplicates
        )
        if isinstance(parsed, dict):
            raw_data = parsed
        else:
            warnings.append("Config root must be an object. Using defaults.")
        for key in raw_data:
            if key not in KNOWN_KEYS:
                warnings.append(
                    f"Unknown config key '{key}' — ignored. Possible typo?"
                )
    except (OSError, UnicodeDecodeError) as exc:
        warnings.append(
            f"Could not read config file ({exc}). Using defaults."
        )
    except json.JSONDecodeError as exc:
        warnings.append(
            f"Invalid JSON config ({exc}). "
            "Only full-line comments supported (#, //, /* */). "
            "Using defaults."
        )
    except ValueError as exc:
        warnings.append(f"{exc}. Using defaults.")

    values: dict[str, Any] = {}
    for key, spec in FIELD_SPECS.items():
        if spec.min_value is None:
            values[key] = _read_json_filename(raw_data, key, warnings)
        elif key in {"width", "height"}:
            values[key] = _read_int_unbounded(raw_data, key, warnings)
        else:
            values[key] = _read_int(raw_data, key, warnings)

    _clamp_maze_dimensions(values, warnings)

    return Config(**values), warnings


def _clamp_maze_dimensions(
    values: dict[str, Any],
    warnings: list[str],
) -> None:
    """Clamp maze dimensions to supported limits with warnings."""
    width = int(values["width"])
    height = int(values["height"])

    if width < MAZE_MIN_WIDTH:
        warnings.append(
            f"width {width} below minimum {MAZE_MIN_WIDTH}, "
            f"clamped to {MAZE_MIN_WIDTH}"
        )
        width = MAZE_MIN_WIDTH
    if width > MAZE_MAX_WIDTH:
        warnings.append(
            f"width {width} above maximum {MAZE_MAX_WIDTH}, "
            f"clamped to {MAZE_MAX_WIDTH}"
        )
        width = MAZE_MAX_WIDTH

    if height < MAZE_MIN_HEIGHT:
        warnings.append(
            f"height {height} below minimum {MAZE_MIN_HEIGHT}, "
            f"clamped to {MAZE_MIN_HEIGHT}"
        )
        height = MAZE_MIN_HEIGHT
    if height > MAZE_MAX_HEIGHT:
        warnings.append(
            f"height {height} above maximum {MAZE_MAX_HEIGHT}, "
            f"clamped to {MAZE_MAX_HEIGHT}"
        )
        height = MAZE_MAX_HEIGHT

    values["width"] = width
    values["height"] = height


def _read_json_filename(
    data: dict[str, Any],
    key: str,
    warnings: list[str],
) -> Any:
    """Read a JSON filename field or return its default value."""
    spec = FIELD_SPECS[key]
    value = data.get(key, spec.default)
    if isinstance(value, str) and value.strip().endswith(".json"):
        return value
    if key in data:
        warnings.append(
            f"Invalid '{key}' (expected a .json filename). "
            f"Using default: {spec.default!r}."
        )
    return spec.default


def _read_int(
    data: dict[str, Any],
    key: str,
    warnings: list[str],
) -> Any:
    """Read an integer field with minimum bound validation."""
    spec = FIELD_SPECS[key]
    assert spec.min_value is not None
    value = data.get(key, spec.default)

    if isinstance(value, bool):
        warnings.append(
            f"Invalid '{key}' (expected int). Using default: {spec.default}."
        )
        return spec.default

    if isinstance(value, int):
        if value < spec.min_value:
            warnings.append(
                f"'{key}' below minimum ({value} < {spec.min_value}). "
                f"Using default: {spec.default}."
            )
            return spec.default
        return value

    if key in data:
        warnings.append(
            f"Invalid '{key}' (expected int). Using default: {spec.default}."
        )
    return spec.default


def _read_int_unbounded(
    data: dict[str, Any],
    key: str,
    warnings: list[str],
) -> Any:
    """Read an integer field without applying bounds checks."""
    spec = FIELD_SPECS[key]
    value = data.get(key, spec.default)

    if isinstance(value, bool):
        warnings.append(
            f"Invalid '{key}' (expected int). Using default: {spec.default}."
        )
        return spec.default

    if isinstance(value, int):
        return value

    if key in data:
        warnings.append(
            f"Invalid '{key}' (expected int). Using default: {spec.default}."
        )
    return spec.default
