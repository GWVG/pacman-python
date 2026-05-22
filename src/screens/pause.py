"""Pause screen stub."""

from __future__ import annotations

import numpy as np
import cv2

import src.constants as C
from src.draw_utils import ui_region
from src.screen_manager import Screen, ScreenManager


class PauseScreen(Screen):
    """Pause overlay with resume, help, and quit actions."""

    def __init__(
        self,
        manager: ScreenManager,
        game_screen: Screen,
    ) -> None:
        """Initialize the pause screen."""
        super().__init__(manager)
        self.game_screen = game_screen
        self.buttons = [
            ("RESUME", "game"),
            ("INSTRUCTIONS", "help"),
            ("QUIT", "quit_confirm"),
        ]

    def draw(self, frame: np.ndarray) -> None:
        """Render paused game background, overlay, and actions."""
        frame[:, :] = 0
        self.game_screen.draw(frame)

        overlay = frame.copy()
        overlay[:, :] = 0
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0.0, frame)

        canvas = ui_region(frame)

        title_y = C.UI_HEIGHT // 3
        buttons_start = (
            C.UI_HEIGHT
            - (len(self.buttons) * (self.BUTTON_HEIGHT + self.BUTTON_SPACING))
            - 80
        )

        self.draw_text(canvas, "PAUSED", title_y, "title", C.WHITE)

        self.draw_buttons(canvas, start_y=buttons_start)

    def controls(self, key: int) -> None:
        """Handle key controls for pause screen."""
        if key in (C.ESC, C.SPACE):
            self.manager.go_to("game")
            return
        if key == C.C_KEY:
            self.manager.go_to("cheat")
            return
        super().controls(key)
