"""Application entrypoint for the Pac-Man project."""

from __future__ import annotations

import os
import sys
from pathlib import Path

import cv2  # noqa: E402
from typing import TYPE_CHECKING  # noqa: E402

from src import load_config  # noqa: E402
from src import HighscoreManager  # noqa: E402
from src import ScreenManager  # noqa: E402
from src import print_warnings  # noqa: E402
import src.constants as C  # noqa: E402
from src.fonts import load_fonts  # noqa: E402

os.environ["QT_QPA_FONTDIR"] = str(
    Path(__file__).resolve().parent / "assets" / "fonts"
)

if TYPE_CHECKING:
    from src.config import Config


def _initial_window_size(cfg: Config) -> tuple[int, int]:
    """Compute startup window size from validated config values."""
    maze_cols = int(cfg.width)
    maze_rows = int(cfg.height)
    maze_pixel_w = maze_cols * C.CELL_SIZE
    maze_pixel_h = maze_rows * C.CELL_SIZE

    window_w = max(C.UI_WIDTH, maze_pixel_w)
    window_h = max(C.UI_HEIGHT, maze_pixel_h + C.HUD_HEIGHT)

    window_w += window_w % 2
    window_h += window_h % 2
    return window_w, window_h


def main() -> int:
    """Run the Pac-Man application entrypoint."""
    if len(sys.argv) != 2:
        print("Usage: python3 pac-man.py <config.json>")
        return 1

    config_path = sys.argv[1]

    if not config_path.endswith(".json"):
        print(f"Error: '{config_path}' is not a JSON file.")
        return 1

    cfg, warnings = load_config(config_path)
    print_warnings(warnings)

    hs = HighscoreManager(cfg.highscore_file)

    hs.load()
    for warning in hs.warnings:
        print(f"[WARN] highscore: {warning}")

    window_w, window_h = _initial_window_size(cfg)

    manager = ScreenManager(
        width=window_w,
        height=window_h,
        title="Pac-Man",
        hs=hs,
        config=cfg,
        fonts=load_fonts(),
    )
    manager.go_to("menu")
    try:
        manager.run()
    finally:
        cv2.destroyAllWindows()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
