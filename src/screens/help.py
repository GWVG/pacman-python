"""Instructions/help screen."""

from __future__ import annotations

import numpy as np

from src.constants import GREY, WHITE, YELLOW
from src.draw_utils import draw_text_left, draw_text_right, ui_region
from src.screen_manager import Screen, ScreenManager


TITLE_Y = 50
CONTROLS_Y = 130
COL_LABEL_X = 180
COL_KEYS_X = 620
ROW_1_Y = 175
ROW_2_Y = 215
RULES_Y = 275
RULE_START_Y = 315
RULE_SPACING = 38
BACK_Y = 520


class HelpScreen(Screen):
    """Display controls and navigation guidance."""

    def __init__(self, manager: ScreenManager) -> None:
        """Initialize help screen with single BACK button."""
        super().__init__(manager)
        self.buttons = [("BACK", "back")]

    def draw(self, frame: np.ndarray) -> None:
        """Render help screen with controls and rules."""
        frame[:, :] = 0
        canvas = ui_region(frame)
        canvas[:, :] = 0

        self.draw_text(canvas, "HOW TO PLAY", TITLE_Y, "title", YELLOW)
        self.draw_text(canvas, "CONTROLS", CONTROLS_Y, "menu", GREY)

        self._draw_control_row(
            canvas,
            "MOVE",
            "ARROWS  /  WASD  /  IJKL",
            ROW_1_Y,
        )
        self._draw_control_row(
            canvas,
            "PAUSE",
            "SPACE  OR  ESC",
            ROW_2_Y,
        )

        self.draw_text(canvas, "RULES", RULES_Y, "menu", GREY)

        rules = [
            "IN THE BEGINNING, THE MAZE WAS CREATED.",
            "THIS HAS MADE A LOT OF GHOSTS VERY ANGRY",
            "AND BEEN WIDELY REGARDED AS A BAD MOVE.",
            "EAT PACGUMS. DON'T GET EATEN. DON'T PANIC.",
        ]
        for i, rule in enumerate(rules):
            self.draw_text(
                canvas, rule, RULE_START_Y + i * RULE_SPACING, "small", WHITE
            )

        self.draw_buttons(canvas, start_y=BACK_Y)

    def _draw_control_row(
        self,
        canvas: np.ndarray,
        label: str,
        keys: str,
        y: int,
    ) -> None:
        """Draw one control row with label left and keys right-anchored."""
        draw_text_left(
            canvas, label, y, self.fonts["small"], WHITE, x=COL_LABEL_X
        )
        draw_text_right(
            canvas, keys, y, self.fonts["small"], YELLOW, x=COL_KEYS_X
        )
