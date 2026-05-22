"""Quit confirmation overlay screen."""

from __future__ import annotations

import cv2
import numpy as np

import src.constants as C
from src.draw_utils import ButtonRect, draw_rounded_rect, ui_region
from src.screen_manager import Screen, ScreenManager

BOX_W = 460
BOX_H = 300
BOX_X1 = (800 - BOX_W) // 2
BOX_Y1 = (600 - BOX_H) // 2
BOX_X2 = BOX_X1 + BOX_W
BOX_Y2 = BOX_Y1 + BOX_H

TITLE_Y = BOX_Y1 + 40
BUTTONS_Y = BOX_Y1 + 120


class QuitConfirmScreen(Screen):
    """Overlay screen asking the player to confirm quitting."""

    def __init__(self, manager: ScreenManager) -> None:
        """Initialize the quit confirmation screen."""
        super().__init__(manager)
        self.buttons = [
            ("YES", "menu"),
            ("NO", "back"),
        ]

    def draw(self, frame: np.ndarray) -> None:
        """Render game background, dim overlay, and confirm dialog."""
        if self.manager.game_screen is not None:
            self.manager.game_screen.draw(frame)
        else:
            frame[:, :] = 0

        overlay = frame.copy()
        overlay[:, :] = C.OVERLAY
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0.0, frame)

        canvas = ui_region(frame)
        self._draw_dialog(canvas)

    def _draw_dialog(self, canvas: np.ndarray) -> None:
        """Draw centered confirmation dialog with border."""
        draw_rounded_rect(
            frame=canvas,
            x1=BOX_X1,
            y1=BOX_Y1,
            x2=BOX_X2,
            y2=BOX_Y2,
            radius=ButtonRect.RADIUS,
            color=(0, 0, 0),
            thickness=-1,
        )
        draw_rounded_rect(
            frame=canvas,
            x1=BOX_X1,
            y1=BOX_Y1,
            x2=BOX_X2,
            y2=BOX_Y2,
            radius=ButtonRect.RADIUS,
            color=C.GREY,
            thickness=2,
        )

        self.draw_text(canvas, "REALLY QUIT?", TITLE_Y, "menu", C.WHITE)
        self.draw_buttons(canvas, start_y=BUTTONS_Y)
