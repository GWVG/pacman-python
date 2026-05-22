"""Game screen backed by the game-layer world engine."""

from __future__ import annotations

import numpy as np
import time

from Cheats import Cheats
from game.MazeGen import MazeGen
from game.World import World, WorldState
import src.constants as C
from src.draw_utils import (
    draw_centered_text,
    draw_text_left,
    draw_text_right,
    get_text_size_pil,
)
from src.screen_manager import Screen, ScreenManager


class GameScreen(Screen):
    """Game screen that hosts and renders a World instance."""

    def __init__(self, manager: ScreenManager) -> None:
        """Initialize world, timer, and cached game-screen reference."""
        super().__init__(manager)
        cfg = manager.config
        self._maze_cols = cfg.width
        self._maze_rows = cfg.height

        self.mazegen = MazeGen(width=self._maze_cols, height=self._maze_rows)

        self.world = World(self.mazegen, score=0, lives=cfg.lives, config=cfg)
        self._maze_pixel_width = self._maze_cols * C.CELL_SIZE
        self._maze_pixel_height = self._maze_rows * C.CELL_SIZE

        self.level: int = 1
        self.time_remaining: float = float(cfg.max_time)
        self._last_frame_t = time.time()
        self._key_buffer: list[str] = []
        self._cheat_timers: dict[str, float] = {}
        self._notification: str = ""
        self._notification_timer: float = 0.0
        self._pending_respawn: bool = False
        manager.game_screen = self
        manager.cheated = False

    def get_cheat(self, name: str, default: float = 0) -> float:
        """Return remaining time for a cheat, or default if not active."""
        return self._cheat_timers.get(name, default)

    def draw(self, frame: np.ndarray) -> None:
        """Render world and HUD."""
        frame[:, :] = 0
        h, w = frame.shape[:2]

        maze_x = max(0, (w - self._maze_pixel_width) // 2)
        maze_y = max(
            0,
            C.HUD_HEIGHT + (h - C.HUD_HEIGHT - self._maze_pixel_height) // 2,
        )

        end_x = maze_x + self._maze_pixel_width
        end_y = maze_y + self._maze_pixel_height

        maze_region = frame[
            maze_y:end_y,
            maze_x:end_x,
        ]

        self._draw_world(maze_region)
        self._draw_hud(frame)

        if self._notification_timer > 0.0:
            self._draw_notification(frame)

    def calc(self, dt: float) -> None:
        """Update world and check transitions."""
        self.time_remaining = max(0.0, self.time_remaining - dt)
        self.world.update(self._last_frame_t)
        self._last_frame_t = time.time()

        if self._notification_timer > 0.0:
            self._notification_timer = max(0.0, self._notification_timer - dt)
        self._tick_cheat_timers(dt)

        if (
                self.world.state is WorldState.LOST or
                self.time_remaining <= 0.0 or
                (self.world.state is WorldState.WON and self.level >= 10)
        ):
            self.manager.final_score = self.world.score
            is_top10 = self.manager.hs.is_top10(self.world.score)
            if is_top10 and not self.manager.cheated:
                self.manager.go_to("save")
            else:
                self.manager.go_to("game_over")
        elif self.world.state is WorldState.WON:
            self.level += 1
            self._advance_level()

    def _advance_level(self) -> None:
        """Create next level with incremented seed and preserved run state."""
        self.level += 1
        self.mazegen.generate()
        self.world = World(
            self.mazegen,
            score=self.world.score,
            lives=self.world.lives,
            config=self.manager.config,
        )
        self.time_remaining = float(self.manager.config.max_time)
        self._last_frame_t = time.time()

    def controls(self, key: int) -> None:
        """Handle pause/navigation and forward movement input to World."""
        if key in C.PAUSE:
            self.manager.go_to("pause")
            return

        if key in C.ARROW_KEYS:
            key = C.ARROW_KEYS[key]

        if key in C.UP_KEYS:
            self.world.on_key(C.ARROW_UP)
        elif key in C.DOWN_KEYS:
            self.world.on_key(C.ARROW_DOWN)
        elif key in C.LEFT_KEYS:
            self.world.on_key(C.ARROW_LEFT)
        elif key in C.RIGHT_KEYS:
            self.world.on_key(C.ARROW_RIGHT)

        if ord(" ") <= key <= ord("~"):
            self._check_cheat_buffer(chr(key).lower())

    def _check_cheat_buffer(self, char: str) -> None:
        """Append char to buffer and check for matching cheat codes."""
        self._key_buffer.append(char.lower())
        self._key_buffer = self._key_buffer[-C.CHEAT_BUFFER_MAX:]
        typed = "".join(self._key_buffer)
        for name, cheat in C.CHEATS.items():
            if typed.endswith(cheat.code):
                self._activate_cheat(name)
                self._key_buffer.clear()
                return

    def _activate_cheat(self, cheat_name: str) -> None:
        """Activate cheat, apply flag to world, start timer if timed."""
        cheat = C.CHEATS.get(cheat_name)
        if cheat is None:
            self.manager.warn(f"Unknown cheat '{cheat_name}' ignored.")
            return

        self.manager.cheated = True
        label = cheat_name.replace("_", " ")

        self.manager.config.cheats ^= cheat.flag
        cheat_state = bool(self.manager.config.cheats & cheat.flag)
        if (cheat.duration is not None and cheat_state and not
                self.manager.config.cheats & Cheats.CHEAT_CHEAT):
            self._cheat_timers[cheat_name] = cheat.duration
            self._notification = f"CHEAT {label}: ON ({int(cheat.duration)}s)"
        else:
            self._cheat_timers.pop(cheat_name, None)
            state_label = "ON" if cheat_state else "OFF"
            self._notification = f"CHEAT {label}: {state_label}"
        self._notification_timer = 2.0

        if self.manager.config.cheats & Cheats.CHEAT_CHEAT:
            self.manager.cheated = False

    def _tick_cheat_timers(self, dt: float) -> None:
        """Count down active cheat timers and deactivate expired cheats."""
        expired = [
            name
            for name, remaining in self._cheat_timers.items()
            if remaining - dt <= 0.0
        ]
        for name in expired:
            cheat = C.CHEATS.get(name)
            if cheat is not None:
                self.world.config.cheats &= ~cheat.flag
            del self._cheat_timers[name]
            label = name.replace("_", " ")
            self._notification = f"CHEAT {label}: EXPIRED"
            self._notification_timer = 2.0

        for name in list(self._cheat_timers):
            self._cheat_timers[name] -= dt

    def _draw_world(self, frame: np.ndarray) -> None:
        """Render maze and entities through the World interface."""
        self.world.draw(frame)

    def _draw_hud(self, frame: np.ndarray) -> None:
        """Draw score, lives, level, and time in the top HUD bar."""
        frame[: C.HUD_HEIGHT, :] = 0

        small_font = self.fonts["small"]
        _text_w, font_h = get_text_size_pil("X", small_font)
        hud_y = max(2, (C.HUD_HEIGHT - font_h) // 2)
        w = frame.shape[1]

        timer_color = C.RED if self.time_remaining <= 10 else C.WHITE

        draw_text_left(
            frame=frame,
            text=f"SCORE {self.world.score}",
            y=hud_y,
            font=small_font,
            color=C.WHITE,
            x=12,
        )

        draw_text_left(
            frame=frame,
            text=f"LIVES {self.world.lives}",
            y=hud_y,
            font=small_font,
            color=C.WHITE,
            x=150,
        )

        draw_text_right(
            frame=frame,
            text=f"LEVEL {self.level}",
            y=hud_y,
            font=small_font,
            color=C.WHITE,
            x=w - 150,
        )

        draw_text_right(
            frame=frame,
            text=f"TIME {int(self.time_remaining)}",
            y=hud_y,
            font=small_font,
            color=timer_color,
            x=w - 12,
        )

    def _draw_notification(self, frame: np.ndarray) -> None:
        """Draw cheat message centered in the HUD bar."""
        small_font = self.fonts["small"]
        _text_w, font_h = get_text_size_pil("X", small_font)
        hud_y = max(2, (C.HUD_HEIGHT - font_h) // 2)
        draw_centered_text(
            frame,
            self._notification,
            hud_y,
            small_font,
            C.YELLOW,
        )
