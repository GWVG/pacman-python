"""Sprite loading helpers for gameplay rendering."""

import cv2
import numpy as np

sprites = cv2.imread("assets.png", cv2.IMREAD_UNCHANGED)


def get_sprite(y: int, x: int, h: int, w: int) -> np.ndarray:
    """Return a sprite slice from the shared sprite sheet."""

    assert sprites is not None
    return sprites[y:y + h, x:x + w]
