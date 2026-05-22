"""Save-name screen for new highscores."""

from __future__ import annotations

import numpy as np

from src.constants import (
    BACKSPACE,
    DELETE,
    ENTER,
    ESC,
    GREY,
    SPACE,
    WHITE,
    YELLOW,
)
import src.constants as C
from src.draw_utils import ui_region
from src.screen_manager import Screen, ScreenManager


class SaveScreen(Screen):
    """Allow entering player name and saving a score."""

    def __init__(self, manager: ScreenManager) -> None:
        """Initialize the save-name screen."""
        super().__init__(manager)
        self.name = ""
        self.buttons = [("SKIP", "menu")]

    def draw(self, frame: np.ndarray) -> None:
        """Render save-name UI and current input."""
        frame[:, :] = 0
        canvas = ui_region(frame)
        canvas[:, :] = 0

        title_y = C.UI_HEIGHT // 6
        score_y = C.UI_HEIGHT // 3
        name_y = C.UI_HEIGHT // 2
        hint_y = name_y + C.UI_HEIGHT // 8
        buttons_start = (
            C.UI_HEIGHT
            - (len(self.buttons) * (self.BUTTON_HEIGHT + self.BUTTON_SPACING))
            - 40
        )

        entries = self.manager.hs.entries
        score = self.manager.final_score
        if not entries or score > entries[0].score:
            title = "NEW HIGH SCORE!"
        else:
            title = "ENTER YOUR NAME"

        self.draw_text(canvas, title, title_y, "title", YELLOW)
        self.draw_text(canvas, f"SCORE: {score}", score_y, "menu", WHITE)
        self.draw_text(canvas, f"NAME: {self.name}_", name_y, "menu", WHITE)
        self.draw_text(
            canvas,
            "PRESS ENTER TO SAVE",
            hint_y,
            "small",
            GREY,
        )

        self.draw_buttons(canvas, start_y=buttons_start)

    def controls(self, key: int) -> None:
        """Handle text input and save action."""
        if key == ESC:
            self.manager.go_to("menu")
            return

        if key in (BACKSPACE, DELETE) and self.name:
            self.name = self.name[:-1]
            return

        if key == ENTER and self.name.strip():
            cleaned = self.name.strip()
            self.manager.hs.add(cleaned, self.manager.final_score)
            self.manager.hs.save()
            self.manager.go_to("highscore")
            return

        if SPACE <= key <= 126 and (chr(key).isalnum() or chr(key) == " "):
            if len(self.name) < 10:
                self.name += chr(key)
