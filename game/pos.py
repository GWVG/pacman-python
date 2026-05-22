"""Helpers for constructing position vectors."""

import numpy as np


def new_pos(x: int, y: int) -> np.ndarray:
    """Create a floating-point position vector."""

    return np.array((x, y), dtype=float)
