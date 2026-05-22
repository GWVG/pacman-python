"""Cheat flag definitions for gameplay modifiers."""

from enum import IntFlag, auto


class Cheats(IntFlag):
    """Store bit flags for all supported cheat effects."""

    SUPER_SPEED = auto()
    INVINCIBILITY = auto()
    GHOST_FREEZE = auto()
    EXTRA_LIVES = auto()
    LEVEL_SKIP = auto()
    GUM_MAGNET = auto()
    CHEAT_CHEAT = auto()
