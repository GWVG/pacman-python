"""Keyboard constants for cv2.waitKeyEx() return values on macOS."""

from dataclasses import dataclass

from Cheats import Cheats

# Fixed UI canvas size — all non-game screens render at this size
UI_WIDTH = 800
UI_HEIGHT = 600

# Cell size — fixed, not user configurable
CELL_SIZE = 37

# HUD bar height
HUD_HEIGHT = 48

# Maze bounds (cells)
MAZE_MIN_WIDTH = 14
MAZE_MAX_WIDTH = 23
MAZE_MIN_HEIGHT = 14
MAZE_MAX_HEIGHT = 23

ARROW_LEFT = 65361
ARROW_UP = 65362
ARROW_RIGHT = 65363
ARROW_DOWN = 65364

# WASD keys
W_UP = ord("w")
A_LEFT = ord("a")
S_DOWN = ord("s")
D_RIGHT = ord("d")

# IJKL keys
I_UP = ord("i")
J_LEFT = ord("j")
K_DOWN = ord("k")
L_RIGHT = ord("l")

ESC = 27
ENTER = 13
BACKSPACE = 8
DELETE = 127

SPACE = ord(" ")
C_KEY = ord("c")

PAUSE = (SPACE, ESC)

ARROW_KEYS = {
    63232: ARROW_UP,
    63233: ARROW_DOWN,
    63234: ARROW_LEFT,
    63235: ARROW_RIGHT,
}

UP_KEYS = {ARROW_UP, W_UP, I_UP}
DOWN_KEYS = {ARROW_DOWN, S_DOWN, K_DOWN}
LEFT_KEYS = {ARROW_LEFT, A_LEFT, J_LEFT}
RIGHT_KEYS = {ARROW_RIGHT, D_RIGHT, L_RIGHT}


@dataclass(frozen=True, slots=True)
class CheatDef:
    """Definition of a single cheat code."""

    code: str
    flag: Cheats
    duration: float | None


CHEATS: dict[str, CheatDef] = {
    "SUPER_SPEED": CheatDef("sonic", Cheats.SUPER_SPEED, 15.0),
    "INVINCIBILITY": CheatDef("invin", Cheats.INVINCIBILITY, 20.0),
    "GHOST_FREEZE": CheatDef("freeze", Cheats.GHOST_FREEZE, 10.0),
    "GUM_MAGNET": CheatDef("magnet", Cheats.GUM_MAGNET, 10),
    "EXTRA_LIVES": CheatDef("lives", Cheats.EXTRA_LIVES, None),
    "LEVEL_SKIP": CheatDef("noclip", Cheats.LEVEL_SKIP, None),
    "CHEAT_CHEAT": CheatDef("imacheater", Cheats.CHEAT_CHEAT, None),
}

CHEAT_BUFFER_MAX: int = max(len(c.code) for c in CHEATS.values())


# --- Colors (RGB) ---
YELLOW = (255, 255, 0)
WHITE = (255, 255, 255)
GREY = (70, 70, 70)
RED = (255, 80, 80)
BLACK = (0, 0, 0)

OVERLAY = (30, 30, 30)
BUTTON_FILL = BLACK
HOVER = WHITE
