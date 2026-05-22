"""Main menu screen for Pac-Man."""

from __future__ import annotations

import numpy as np

import src.constants as C
from src.draw_utils import draw_sprite, ui_region
from src.screen_manager import Screen, ScreenManager


class MenuScreen(Screen):
    """Main menu screen with clickable buttons and highscore preview."""

    def __init__(self, manager: ScreenManager) -> None:
        """Initialize the menu screen."""
        super().__init__(manager)
        self.buttons = [
            ("PLAY", "game"),
            ("INSTRUCTIONS", "help"),
            ("HIGH SCORES", "highscore"),
        ]

    def draw(self, frame: np.ndarray) -> None:
        """Render the menu UI on a black background."""
        frame[:, :] = 0
        canvas = ui_region(frame)
        canvas[:, :] = 0

        title_y = C.UI_HEIGHT // 8
        subtitle_y = title_y + C.UI_HEIGHT // 12

        entries = self.manager.hs.get_top10()[:3]
        y = 450
        if not entries:
            self.draw_text(canvas, "NO HIGHSCORES YET", y, "small", C.WHITE)
        else:
            for i, entry in enumerate(entries, start=1):
                text = f"{i}. {entry.name} - {entry.score} pts"
                self.draw_text(
                    canvas, text, y + (i - 1) * 28, "small", C.WHITE
                )

        self.draw_text(canvas, "PAC-MAN", title_y, "title", C.YELLOW)
        self.draw_text(
            canvas, "by svan-den & gvan-gom", subtitle_y, "small", C.WHITE
        )
        self._draw_sprites(canvas)

        self.draw_buttons(canvas, 210)

    def _draw_sprites(self, canvas: np.ndarray) -> None:
        """Draw Pac-Man and four ghosts between subtitle and buttons."""
        from game.Sprites import get_sprite

        size = 20
        spacing = 20
        total_w = 5 * size + 6 * spacing
        start_x = (C.UI_WIDTH - total_w) // 2 + size // 2
        cy = 170

        pacman_sprite = get_sprite(104, 851, 35, 35)
        draw_sprite(canvas, pacman_sprite, cx=start_x, cy=cy, size=size)

        for i in range(4):
            ghost_sprite = get_sprite(104, 651 + i * 50, 35, 35)
            cx = start_x + (i + 2) * (size + spacing)
            draw_sprite(canvas, ghost_sprite, cx=cx, cy=cy, size=size)

    def controls(self, key: int) -> None:
        """Handle keyboard input."""
        if key in (ord("q"), C.ESC):
            self.manager.quit()
        super().controls(key)
