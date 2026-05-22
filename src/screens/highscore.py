"""Highscore screen implementation."""

from __future__ import annotations

import numpy as np

from src.constants import GREY, WHITE, YELLOW
import src.constants as C
from src.draw_utils import get_text_size_pil, ui_region
from src.screen_manager import Screen, ScreenManager


class HighscoreScreen(Screen):
    """Screen that displays top highscores and allows returning to menu."""

    def __init__(self, manager: ScreenManager) -> None:
        """Initialize the highscore screen."""
        super().__init__(manager)
        self.from_save = self.manager.factory.previous_state == "save"
        if self.from_save:
            self.buttons = [("PLAY AGAIN", "game"), ("MAIN MENU", "menu")]
        else:
            self.buttons = [("BACK", "back")]

    def draw(self, frame: np.ndarray) -> None:
        """Render highscore list and back button."""
        frame[:, :] = 0
        canvas = ui_region(frame)
        canvas[:, :] = 0
        title_y = C.UI_HEIGHT // 10
        self.draw_text(canvas, "HIGH SCORES", title_y, "title", YELLOW)
        self._draw_scores(canvas)
        self.draw_buttons(canvas, self._buttons_y())

    def _scores_start_y(self) -> int:
        """Return y position where score list starts."""
        title_h = get_text_size_pil("HIGH SCORES", self.fonts["title"])[1]
        return C.UI_HEIGHT // 10 + title_h + C.UI_HEIGHT // 12

    def _buttons_y(self) -> int:
        """Return y position where buttons start."""
        offset = (self.BUTTON_HEIGHT + self.BUTTON_SPACING) * len(
            self.buttons
        )
        return C.UI_HEIGHT - offset - 20

    def _draw_scores(self, frame: np.ndarray) -> None:
        """Render the top 10 score entries."""
        entries = self.manager.hs.entries[:10]
        if not entries:
            self.draw_text(
                frame,
                "NO SCORES YET",
                C.UI_HEIGHT // 2,
                "menu",
                GREY,
            )
            return

        start_y = self._scores_start_y()
        max_height = self._buttons_y() - start_y - 20
        spacing = max(1, min(40, max_height // len(entries)))

        for i, entry in enumerate(entries, start=1):
            line = f"{i}. {entry.name:<12} {entry.score:>10} pts"
            self.draw_text(
                frame, line, start_y + (i - 1) * spacing, "small", WHITE
            )
