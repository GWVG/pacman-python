"""Cheat information screen."""

from __future__ import annotations

from typing import cast

import numpy as np
import cv2

import src.constants as C
from src.draw_utils import (
    ButtonRect,
    draw_centered_text,
    draw_rounded_rect,
    draw_text_left,
    draw_text_right,
    ui_region,
)
from src.screen_manager import Screen, ScreenManager
from src.screens.game import GameScreen

BOX_W = 520
BOX_X1 = (800 - BOX_W) // 2
BOX_X2 = BOX_X1 + BOX_W

N_ROWS = len(C.CHEATS)
ROW_H = 38
ROW_SPACING = ROW_H
TITLE_H = 70
BUTTON_H = 55
PAD = 20

BOX_H = PAD + TITLE_H + N_ROWS * ROW_H + PAD + BUTTON_H + PAD
BOX_Y1 = (600 - BOX_H) // 2
BOX_Y2 = BOX_Y1 + BOX_H

COL_LEFT = BOX_X1 + 60
COL_RIGHT = BOX_X2 - 60
COL_MID = (COL_LEFT + COL_RIGHT) // 2 - 20
ROWS_START_Y = BOX_Y1 + PAD + TITLE_H
BACK_Y = BOX_Y2 - BUTTON_H - PAD


class CheatScreen(Screen):
    """Display available cheats and their input codes."""

    def __init__(
        self,
        manager: ScreenManager,
        game_screen: Screen | None = None,
    ) -> None:
        """Initialize cheat screen with single BACK button."""
        super().__init__(manager)
        _ = game_screen
        self.buttons = [("BACK", "back")]

    def draw(self, frame: np.ndarray) -> None:
        """Render cheat codes dialog over game background."""
        frame[:, :] = 0
        if self.manager.game_screen is not None:
            self.manager.game_screen.draw(frame)

        overlay = frame.copy()
        overlay[:, :] = C.OVERLAY
        cv2.addWeighted(overlay, 0.6, frame, 0.4, 0.0, frame)

        canvas = ui_region(frame)
        self._draw_dialog(canvas)
        self._draw_cheat_list(canvas)
        self.draw_buttons(canvas, start_y=BACK_Y)

    def _draw_dialog(self, canvas: np.ndarray) -> None:
        """Draw dark rounded dialog box with title."""
        draw_rounded_rect(
            canvas,
            BOX_X1,
            BOX_Y1,
            BOX_X2,
            BOX_Y2,
            ButtonRect.RADIUS,
            C.BLACK,
            -1,
        )
        draw_rounded_rect(
            canvas,
            BOX_X1,
            BOX_Y1,
            BOX_X2,
            BOX_Y2,
            ButtonRect.RADIUS,
            C.GREY,
            2,
        )
        draw_centered_text(
            canvas,
            "CHEAT CODES",
            BOX_Y1 + PAD + 10,
            self.fonts["menu"],
            C.YELLOW,
        )

    def _cheat_status(self, cheat_name: str) -> str:
        """Return display status string for a cheat."""
        cheat = C.CHEATS[cheat_name]
        if cheat.duration is None:
            return "+LIFE" if cheat_name == "EXTRA_LIVES" else ""
        game_screen = self.manager.game_screen
        if game_screen is None:
            return "OFF"
        game_screen = cast(GameScreen, game_screen)
        remaining = game_screen.get_cheat(cheat_name, 0.0)
        return f"{int(remaining) + 1}s" if remaining > 0.0 else "OFF"

    def _draw_cheat_list(self, canvas: np.ndarray) -> None:
        """Draw cheat name, code and status columns inside dialog."""
        for i, (name, cheat) in enumerate(C.CHEATS.items()):
            label = name.replace("_", " ")
            status = self._cheat_status(name)
            color = (
                C.YELLOW
                if status not in ("OFF", "SKIP", "+LIFE")
                else C.WHITE
            )
            row_y = ROWS_START_Y + i * ROW_SPACING
            draw_text_left(
                canvas, label, row_y, self.fonts["small"], C.WHITE, x=COL_LEFT
            )
            draw_text_left(
                canvas,
                f"[ {cheat.code} ]",
                row_y,
                self.fonts["small"],
                C.GREY,
                x=COL_MID,
            )
            draw_text_right(
                canvas,
                status,
                row_y,
                self.fonts["small"],
                color,
                x=COL_RIGHT,
            )

    def controls(self, key: int) -> None:
        """Return to previous screen on escape."""
        if key == C.ESC:
            self.manager.go_back()
            return
        super().controls(key)
