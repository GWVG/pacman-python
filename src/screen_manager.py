"""Screen abstractions and the main screen manager loop."""

from __future__ import annotations

from abc import ABC, abstractmethod
import time
from typing import TYPE_CHECKING

from PIL import ImageFont
import cv2
import numpy as np

from src.draw_utils import ButtonRect, draw_button, draw_centered_text
import src.constants as C

if TYPE_CHECKING:
    from src.config import Config
    from src.highscore import HighscoreManager


class Screen(ABC):
    """Abstract base class for all screens."""

    BUTTON_WIDTH = ButtonRect.WIDTH
    BUTTON_HEIGHT = ButtonRect.HEIGHT
    BUTTON_SPACING = ButtonRect.SPACING
    use_ui_mouse_coords = True

    def __init__(self, manager: ScreenManager) -> None:
        """Initialize shared screen state."""
        self.manager = manager
        self.mouse_x: int = 0
        self.mouse_y: int = 0
        self.buttons: list[tuple[str, str]] = []
        self._button_rects: list[ButtonRect] = []

    @property
    def fonts(self) -> dict[str, ImageFont.FreeTypeFont]:
        """Shortcut to manager fonts."""
        return self.manager.fonts

    def draw_text(
        self,
        frame: np.ndarray,
        text: str,
        y: int,
        font_key: str,
        color: tuple[int, int, int],
    ) -> None:
        """Draw centered text using a font key shorthand."""
        draw_centered_text(frame, text, y, self.fonts[font_key], color)

    @abstractmethod
    def draw(self, frame: np.ndarray) -> None:
        """Render the screen onto the provided frame."""

    def calc(self, dt: float) -> None:
        """Update screen logic."""

    def draw_buttons(self, frame: np.ndarray, start_y: int) -> None:
        """Draw all buttons as a centered column starting at start_y."""
        _, width = frame.shape[:2]
        center_x = width // 2
        step = ButtonRect.HEIGHT + ButtonRect.SPACING
        self._button_rects = [
            ButtonRect(
                x=center_x,
                y=start_y + index * step,
                label=label,
                dest=dest,
            )
            for index, (label, dest) in enumerate(self.buttons)
        ]
        for rect in self._button_rects:
            hovered = rect.contains(self.mouse_x, self.mouse_y)
            draw_button(frame, rect, hovered, self.fonts)

    def on_mouse(self, event: int, x: int, y: int, **_: object) -> None:
        """Handle mouse movement and button clicks."""
        if event == cv2.EVENT_MOUSEMOVE:
            mx, my = self._to_canvas_coords(x, y)
            self.mouse_x = mx
            self.mouse_y = my
            return
        if event != cv2.EVENT_LBUTTONDOWN:
            return
        mx, my = self._to_canvas_coords(x, y)
        self._handle_click(mx, my)

    def _to_canvas_coords(self, x: int, y: int) -> tuple[int, int]:
        """Convert window coords to fixed UI-canvas coords."""
        if not self.use_ui_mouse_coords:
            return x, y

        frame_w = self.manager.window_width
        frame_h = self.manager.window_height
        x_off = max(0, (frame_w - C.UI_WIDTH) // 2)
        y_off = max(0, (frame_h - C.UI_HEIGHT) // 2)
        return x - x_off, y - y_off

    def _handle_click(self, x: int, y: int) -> None:
        """Handle a left mouse button click."""
        for rect in self._button_rects:
            if rect.contains(x, y):
                self.manager.go_to(rect.dest)
                return

    def controls(self, key: int) -> None:
        """Trigger button action if key matches a button's first letter."""
        if key == C.ENTER and self.buttons:
            self.manager.go_to(self.buttons[0][1])
        for label, dest in self.buttons:
            if key == ord(label[0].lower()):
                self.manager.go_to(dest)
                return
        if key in (C.ESC, ord("q")):
            self.manager.go_back()
            return


class ScreenManager:
    """Owns the active screen and runs the main game loop."""

    def __init__(
        self,
        width: int,
        height: int,
        title: str,
        hs: HighscoreManager,
        config: Config,
        fonts: dict[str, "ImageFont.FreeTypeFont"],
        fps: int = 60,
    ) -> None:
        """Initialize a screen manager."""
        self.width = width
        self.height = height
        self.window_width = width
        self.window_height = height
        self.title = title
        self.hs: HighscoreManager = hs
        self.config = config
        self.fonts = fonts
        self.fps = fps
        self.current: Screen | None = None
        self.game_screen: Screen | None = None
        self.final_score: int = 0
        self.warnings: list[str] = []
        self.running = False
        self.cheated = False

        from src.screen_factory import ScreenFactory

        self.factory: ScreenFactory = ScreenFactory(self)

    def set_screen(self, screen: Screen) -> None:
        """Set the active screen instance."""
        self.current = screen

    def warn(self, message: str) -> None:
        """Log a runtime warning and print it immediately."""
        self.warnings.append(message)
        print(f"[WARN] {message}")

    def go_to(self, state: str) -> None:
        """Transition to a new screen state via the factory."""
        if state == "back":
            self.factory.go_back()
            return
        self.factory.go_to(state)

    def go_back(self) -> None:
        """Return to the previous screen state via the factory."""
        self.factory.go_back()

    def run(self) -> None:
        """Run the main update/draw loop until quit or window close."""
        if self.current is None:
            raise RuntimeError("No active screen set before run().")

        cv2.namedWindow(self.title, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.title, self.window_width, self.window_height)
        cv2.setMouseCallback(self.title, self._dispatch_mouse)

        frame_duration = 1.0 / float(self.fps)
        self.running = True
        last_time = time.perf_counter()
        next_frame_time = last_time + frame_duration

        while self.running:
            frame = np.zeros(
                (self.window_height, self.window_width, 3),
                dtype=np.uint8,
            )
            now = time.perf_counter()
            dt = now - last_time
            last_time = now

            self.current.calc(dt)
            self.current.draw(frame)

            cv2.imshow(self.title, frame)

            key = cv2.waitKeyEx(1)
            if key != -1:
                self.current.controls(key)

            # Check if the window is still visible
            try:
                if cv2.getWindowProperty(self.title, cv2.WND_PROP_VISIBLE) < 1:
                    self.running = False
                    break
            except cv2.error:
                self.running = False
                break

            sleep_for = next_frame_time - time.perf_counter()
            if sleep_for > 0.0:
                time.sleep(sleep_for)

            next_frame_time = time.perf_counter() + frame_duration

    def quit(self) -> None:
        """Request loop termination."""
        self.running = False

    def _dispatch_mouse(
        self,
        event: int,
        x: int,
        y: int,
        flags: int,
        param: object,
    ) -> None:
        """Forward OpenCV mouse events to the active screen."""
        if self.current is None:
            return
        self.current.on_mouse(
            event,
            x,
            y,
            flags=flags,
            param=param,
        )

    def compute_window_size(
        self,
        maze_pixel_width: int,
        maze_pixel_height: int,
    ) -> tuple[int, int]:
        """Return window dimensions that fit maze plus HUD."""
        w = max(C.UI_WIDTH, maze_pixel_width)
        h = max(C.UI_HEIGHT, maze_pixel_height + C.HUD_HEIGHT)
        w = w + (w % 2)
        h = h + (h % 2)
        return w, h

    def set_window_size(self, width: int, height: int) -> None:
        """Store current window dimensions without resizing live window."""
        self.window_width = width
        self.window_height = height
        self.width = width
        self.height = height
