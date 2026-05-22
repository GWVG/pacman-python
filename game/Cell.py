"""Cell wall bit flags for generated mazes."""

from enum import IntFlag


class Cell(IntFlag):
    """Enum representing the walls and states of a cell in the maze."""

    NONE = 0
    NORTH = 0b0001
    EAST = 0b0010
    SOUTH = 0b0100
    WEST = 0b1000
    FULL = NORTH | EAST | SOUTH | WEST

    def __str__(self) -> str:
        """Returns a hexadecimal string representation."""
        value = self.value & 0xF

        return f"{value:X}"
