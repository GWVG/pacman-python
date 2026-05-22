"""Game-over screen."""

from __future__ import annotations

import numpy as np

from src.constants import ENTER, ESC, RED, WHITE
import src.constants as C
from src.draw_utils import ui_region
from src.screen_manager import Screen, ScreenManager

CHEAT_MESSAGES = [
    "YOU CHEATED NOT ONLY THE GAME, BUT YOURSELF",
    "Error: INTEGRITY_NOT_FOUND: Cheating is invalid in this scope",
    "SO LONG AND THANKS FOR ALL THE CHEATS",
    "CHEATING DETECTED, THE BOCAL HAS BEEN NOTIFIED",
    "YOUR SCORE: -42. THE ANSWER, BUT NOT THE QUESTION.",
]


class GameOverScreen(Screen):
    """Display final score and restart/menu actions."""

    def __init__(self, manager: ScreenManager) -> None:
        """Initialize the game-over screen."""
        super().__init__(manager)
        self.buttons = [("RESTART", "game"), ("MAIN MENU", "menu")]

    def draw(self, frame: np.ndarray) -> None:
        """Render game-over information and actions."""
        frame[:, :] = 0
        canvas = ui_region(frame)
        canvas[:, :] = 0
        score = -42 if self.manager.cheated else self.manager.final_score

        title_y = C.UI_HEIGHT // 5
        score_y = C.UI_HEIGHT // 3
        message_y = C.UI_HEIGHT // 2
        buttons_start = (
            C.UI_HEIGHT
            - (len(self.buttons) * (self.BUTTON_HEIGHT + self.BUTTON_SPACING))
            - 40
        )

        if self.manager.cheated:
            pts = max(1, self.manager.config.pts_pacgum)
            msg = CHEAT_MESSAGES[(score // pts) % len(CHEAT_MESSAGES)]
            self.draw_text(canvas, msg, message_y, "small", RED)

        title = "GAME OVER"
        message = f"SCORE: {score}"
        self.draw_text(canvas, title, title_y, "title", RED)
        self.draw_text(canvas, message, score_y, "menu", WHITE)

        self.draw_buttons(canvas, start_y=buttons_start)

    def controls(self, key: int) -> None:
        """Handle keyboard shortcuts."""
        if key == ESC:
            self.manager.go_to("menu")
        elif key == ENTER:
            self.manager.go_to("game")
        super().controls(key)
