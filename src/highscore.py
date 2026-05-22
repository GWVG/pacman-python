"""Highscore persistence for Pac-Man."""

from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
import re
from typing import Any

_NAME_PATTERN = re.compile(r"^[A-Za-z0-9 ]+$")


@dataclass(frozen=True, slots=True)
class HighscoreEntry:
    """One highscore entry."""

    name: str
    score: int


class HighscoreManager:
    """Load and save highscore entries from a JSON file."""

    def __init__(self, filename: str | Path) -> None:
        """Initialize manager with the highscore file path."""
        self._path = Path(filename)
        self.entries: list[HighscoreEntry] = []
        self.warnings: list[str] = []

    def load(self) -> None:
        """Load entries from disk into memory."""
        self.entries = []
        self.warnings = []

        if not self._path.exists():
            return

        try:
            with self._path.open("r", encoding="utf-8") as file_handle:
                raw_text = file_handle.read()
        except OSError as exc:
            self.warnings.append(f"failed to read {self._path.name}: {exc}")
            return

        if raw_text.strip() == "":
            return

        try:
            payload = json.loads(raw_text)
        except json.JSONDecodeError as exc:
            self.warnings.append(f"{self._path.name} is invalid JSON: {exc}")
            return

        if not isinstance(payload, list):
            self.warnings.append(
                f"{self._path.name} root is not a list — skipped"
            )
            return

        for index, item in enumerate(payload):
            entry = self._parse_entry(item, index)
            if entry is not None:
                self.entries.append(entry)

        self._sort_and_trim()

    def save(self) -> None:
        """Save current in-memory entries to disk as JSON."""
        serializable_entries = [asdict(entry) for entry in self.entries]

        try:
            self._path.parent.mkdir(parents=True, exist_ok=True)
            with self._path.open("w", encoding="utf-8") as file_handle:
                json.dump(serializable_entries, file_handle, indent=2)
                file_handle.write("\n")
        except OSError as exc:
            self.warnings.append(f"could not save highscores: {exc}")
            return

    def _sort_and_trim(self) -> None:
        """Sort entries by score and keep only the top 10."""
        self.entries.sort(key=lambda e: e.score, reverse=True)
        if len(self.entries) > 10:
            cutoff = self.entries[9].score
            self.entries = [e for e in self.entries if e.score >= cutoff]

    def is_top10(self, score: int) -> bool:
        """Return True when ``score`` qualifies for the current top 10."""
        if not self.entries or len(self.entries) < 10:
            return True
        return score > min(entry.score for entry in self.entries)

    def add(self, name: str, score: int) -> None:
        """Validate and add a highscore entry, then keep top 10 only."""
        if not self._is_valid_name(name):
            return

        if not self._is_valid_score(score):
            return

        self.entries.append(HighscoreEntry(name=name.strip(), score=score))
        self._sort_and_trim()

    def get_top10(self) -> list[HighscoreEntry]:
        """Return a new descending list with the top entries including ties."""
        sorted_entries = sorted(
            self.entries,
            key=lambda entry: entry.score,
            reverse=True,
        )
        if len(sorted_entries) <= 10:
            return sorted_entries

        cutoff = sorted_entries[9].score
        return [entry for entry in sorted_entries if entry.score >= cutoff]

    def _parse_entry(self, item: Any, index: int) -> HighscoreEntry | None:
        """Validate and convert one JSON item into a highscore entry."""
        if not isinstance(item, dict):
            self.warnings.append(f"entry {index}: not an object — skipped")
            return None

        name = item.get("name")
        score = item.get("score")

        if not isinstance(name, str):
            self.warnings.append(
                f"entry {index}: 'name' missing or not a string — skipped"
            )
            return None

        stripped_name = name.strip()
        if not stripped_name:
            self.warnings.append(
                f"entry {index}: name is empty after trimming — skipped"
            )
            return None

        if len(stripped_name) > 10:
            self.warnings.append(
                f"entry {index}: name '{stripped_name}' too long "
                f"({len(stripped_name)} > 10) — skipped"
            )
            return None

        if not _NAME_PATTERN.fullmatch(stripped_name):
            self.warnings.append(
                f"entry {index}: name '{stripped_name}' has invalid "
                "characters — skipped"
            )
            return None

        if isinstance(score, bool) or not isinstance(score, int):
            self.warnings.append(
                f"entry {index}: 'score' missing or not an int — skipped"
            )
            return None

        if score < 0:
            self.warnings.append(
                f"entry {index}: score {score} is negative — skipped"
            )
            return None

        return HighscoreEntry(name=stripped_name, score=score)

    def _is_valid_name(self, value: Any) -> bool:
        """Return True when name matches project constraints."""
        if not isinstance(value, str):
            return False
        value = value.strip()
        if not value or len(value) > 10:
            return False
        return bool(_NAME_PATTERN.fullmatch(value))

    def _is_valid_score(self, value: Any) -> bool:
        """Return True when score is a non-negative integer."""
        if isinstance(value, bool):
            return False
        return isinstance(value, int) and value >= 0
