"""Reusable drawing helpers for OpenCV/PIL screens."""

from __future__ import annotations

from dataclasses import dataclass

from PIL import Image, ImageDraw, ImageFont
import cv2
import numpy as np

from src.constants import BUTTON_FILL, GREY, HOVER, UI_HEIGHT, UI_WIDTH


@dataclass(frozen=True, slots=True)
class ButtonRect:
    """Rectangle used for button rendering and hit detection."""

    WIDTH = 400
    HEIGHT = 55
    RADIUS = 12
    SPACING = 20

    x: int
    y: int
    label: str
    dest: str

    def contains(self, mx: int, my: int) -> bool:
        """Return True if (x, y) falls within this button."""
        return (
            self.x - self.WIDTH // 2 <= mx <= self.x + self.WIDTH // 2
            and self.y <= my <= self.y + self.HEIGHT
        )


def draw_text(
    frame: np.ndarray,
    text: str,
    x: int,
    y: int,
    font: ImageFont.FreeTypeFont,
    color: tuple[int, int, int],
) -> None:
    """Draw text on a cv2 frame using a PIL TrueType font."""
    img_pil = Image.fromarray(cv2.cvtColor(frame, cv2.COLOR_BGR2RGB))
    draw = ImageDraw.Draw(img_pil)
    draw.text((x, y), text, font=font, fill=color)
    frame[:] = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)


def get_text_size_pil(
    text: str,
    font: ImageFont.FreeTypeFont,
) -> tuple[int, int]:
    """Return rendered width and height for text using a PIL font."""
    dummy = Image.new("RGB", (1, 1), (0, 0, 0))
    draw = ImageDraw.Draw(dummy)
    bbox = draw.textbbox((0, 0), text, font=font)
    return int(bbox[2] - bbox[0]), int(bbox[3] - bbox[1])


def draw_centered_text(
    frame: np.ndarray,
    text: str,
    y: int,
    font: ImageFont.FreeTypeFont,
    color: tuple[int, int, int],
) -> None:
    """Draw horizontally centered text with PIL rendering."""
    text_width, _ = get_text_size_pil(text, font)
    frame_width = int(frame.shape[1])
    x = (frame_width - text_width) // 2
    draw_text(frame=frame, text=text, x=x, y=y, font=font, color=color)


def draw_text_left(
    frame: np.ndarray,
    text: str,
    y: int,
    font: ImageFont.FreeTypeFont,
    color: tuple[int, int, int],
    x: int = 20,
) -> None:
    """Draw left-anchored text at x/y using a PIL font."""
    draw_text(frame=frame, text=text, x=x, y=y, font=font, color=color)


def draw_text_right(
    frame: np.ndarray,
    text: str,
    y: int,
    font: ImageFont.FreeTypeFont,
    color: tuple[int, int, int],
    x: int = 20,
) -> None:
    """Draw right-anchored text where x is the text right edge."""
    text_width, _ = get_text_size_pil(text, font)
    draw_text(
        frame=frame,
        text=text,
        x=x - text_width,
        y=y,
        font=font,
        color=color,
    )


def draw_sprite(
    frame: np.ndarray,
    sprite: np.ndarray,
    cx: int,
    cy: int,
    size: int = 40,
) -> None:
    """Draw sprite centered at (cx, cy), resized to size x size."""
    rgb = cv2.resize(sprite[:, :, :3], (size, size))
    x1, y1 = cx - size // 2, cy - size // 2
    x2, y2 = x1 + size, y1 + size
    if x1 < 0 or y1 < 0 or x2 > frame.shape[1] or y2 > frame.shape[0]:
        return
    if sprite.shape[2] == 4:
        mask = cv2.resize(sprite[:, :, 3], (size, size)) > 0
        frame[y1:y2, x1:x2][mask] = rgb[mask]
    else:
        frame[y1:y2, x1:x2] = rgb


def ui_region(frame: np.ndarray) -> np.ndarray:
    """Return centered fixed-size UI subframe as a numpy view."""
    h, w = frame.shape[:2]
    y_off = max(0, (h - UI_HEIGHT) // 2)
    x_off = max(0, (w - UI_WIDTH) // 2)
    return frame[y_off:y_off + UI_HEIGHT, x_off:x_off + UI_WIDTH]


def draw_rounded_rect(
    frame: np.ndarray,
    x1: int,
    y1: int,
    x2: int,
    y2: int,
    radius: int,
    color: tuple[int, int, int],
    thickness: int,
) -> None:
    """Draw a rounded rectangle in-place."""
    width = max(0, x2 - x1)
    height = max(0, y2 - y1)
    max_radius = min(width // 2, height // 2)
    r = max(0, min(radius, max_radius))
    bgr = _rgb_to_bgr(color)

    if r == 0:
        cv2.rectangle(frame, (x1, y1), (x2, y2), bgr, thickness, cv2.LINE_AA)
        return

    if thickness < 0:
        cv2.rectangle(frame, (x1 + r, y1), (x2 - r, y2), bgr, -1, cv2.LINE_AA)
        cv2.rectangle(frame, (x1, y1 + r), (x2, y2 - r), bgr, -1, cv2.LINE_AA)
        cv2.circle(frame, (x1 + r, y1 + r), r, bgr, -1, cv2.LINE_AA)
        cv2.circle(frame, (x2 - r, y1 + r), r, bgr, -1, cv2.LINE_AA)
        cv2.circle(frame, (x1 + r, y2 - r), r, bgr, -1, cv2.LINE_AA)
        cv2.circle(frame, (x2 - r, y2 - r), r, bgr, -1, cv2.LINE_AA)
        return

    cv2.line(frame, (x1 + r, y1), (x2 - r, y1), bgr, thickness, cv2.LINE_AA)
    cv2.line(frame, (x1 + r, y2), (x2 - r, y2), bgr, thickness, cv2.LINE_AA)
    cv2.line(frame, (x1, y1 + r), (x1, y2 - r), bgr, thickness, cv2.LINE_AA)
    cv2.line(frame, (x2, y1 + r), (x2, y2 - r), bgr, thickness, cv2.LINE_AA)

    cv2.ellipse(
        frame,
        (x1 + r, y1 + r),
        (r, r),
        180,
        0,
        90,
        bgr,
        thickness,
        cv2.LINE_AA,
    )
    cv2.ellipse(
        frame,
        (x2 - r, y1 + r),
        (r, r),
        270,
        0,
        90,
        bgr,
        thickness,
        cv2.LINE_AA,
    )
    cv2.ellipse(
        frame,
        (x2 - r, y2 - r),
        (r, r),
        0,
        0,
        90,
        bgr,
        thickness,
        cv2.LINE_AA,
    )
    cv2.ellipse(
        frame,
        (x1 + r, y2 - r),
        (r, r),
        90,
        0,
        90,
        bgr,
        thickness,
        cv2.LINE_AA,
    )


def draw_button(
    frame: np.ndarray,
    button: ButtonRect,
    hovered: bool,
    fonts: dict[str, ImageFont.FreeTypeFont],
) -> None:
    """Draw one button with hover-aware style."""
    x1 = button.x - ButtonRect.WIDTH // 2
    y1 = button.y
    x2 = button.x + ButtonRect.WIDTH // 2
    y2 = button.y + ButtonRect.HEIGHT
    r = ButtonRect.RADIUS
    col = HOVER if hovered else GREY
    draw_rounded_rect(
        frame=frame,
        x1=x1,
        y1=y1,
        x2=x2,
        y2=y2,
        radius=r,
        color=BUTTON_FILL,
        thickness=-1,
    )
    draw_rounded_rect(
        frame=frame,
        x1=x1,
        y1=y1,
        x2=x2,
        y2=y2,
        radius=r,
        color=col,
        thickness=2,
    )

    font = fonts.get("menu")
    if not isinstance(font, ImageFont.FreeTypeFont):
        return

    text_width, text_height = get_text_size_pil(button.label, font)
    x = x1 + ((x2 - x1) - text_width) // 2
    y = y1 + ((y2 - y1) - text_height) // 2 - 1
    draw_text(frame, button.label, x, y, font, col)


def _rgb_to_bgr(color: tuple[int, int, int]) -> tuple[int, int, int]:
    """Convert an RGB tuple into OpenCV BGR order."""
    r, g, b = color
    return b, g, r
