"""Directional vector helpers for maze movement."""

from typing import Any, Iterator
from typing_extensions import Self

import numpy as np

from game.Cell import Cell


class Direction(np.ndarray):
    """Represent a valid maze movement direction as a NumPy vector."""

    # allowed directions
    _allowed = {
        (1, 0): ("x", 0, Cell.EAST),  # east
        (-1, 0): ("x", 1, Cell.WEST),  # west
        (0, 1): ("y", 2, Cell.SOUTH),  # south
        (0, -1): ("y", 3, Cell.NORTH),  # north
    }

    def __new__(cls, vector: Any) -> Any:
        """Create a direction instance from a vector-like value."""

        obj = np.asarray(vector, dtype=int).view(cls)
        vec = tuple(obj)

        if vec in cls._allowed:
            axis, index, cell_wall = cls._allowed[vec]
        else:
            obj = np.array((0, 0), dtype=int).view(cls)
            axis = None
            index = -1
            cell_wall = Cell.NONE

        obj.axis = axis
        obj.index = index
        obj.cell_wall = cell_wall

        return obj

    def __array_finalize__(self, obj: Any) -> None:
        """Propagate direction metadata after NumPy operations."""

        if obj is None:
            return
        self.axis = getattr(obj, "axis", None)
        self.index = getattr(obj, "index", -1)
        self.cell_wall = getattr(obj, "cell_wall", None)

    def __array_ufunc__(
        self, ufunc: Any, method: Any, *inputs: Any, **kwargs: Any
    ) -> Any:
        """Apply NumPy ufuncs while preserving direction safety rules."""

        # Reject Direction + Direction
        if ufunc is np.add:
            if sum(isinstance(x, Direction) for x in inputs) == 2:
                raise TypeError("Direction + Direction is not allowed")

        # Convert Direction inputs to plain ndarray
        new_inputs = [
            np.asarray(x) if isinstance(x, Direction) else x for x in inputs
        ]

        result = getattr(ufunc, method)(*new_inputs, **kwargs)

        # Always return plain ndarray
        return np.asarray(result)

    def __repr__(self) -> str:
        """Return a debug representation of the direction."""

        return f"Direction({tuple(self)},axis={self.axis},index={self.index})"

    @classmethod
    def iter(cls) -> Iterator[Self]:
        """Yield every allowed movement direction."""

        for vec in cls._allowed:
            yield cls(vec)
