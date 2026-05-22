"""Maze generator wrapper used by the gameplay engine."""

from mazegenerator.mazegenerator import MazeGenerator
import numpy as np

from game.Cell import Cell

FIXED_SEED = 42


class MazeGen(MazeGenerator):
    """Generate mazes and expose them as NumPy arrays."""

    np_maze: np.ndarray

    def __init__(self, width: int, height: int):
        """Initialize a maze generator with the configured defaults."""

        super().__init__(size=(width, height), perfect=False, seed=FIXED_SEED)

    def generate(self, seed: int = 0) -> None:
        """Generate a maze and cache its NumPy representation."""

        super().generate(seed)
        self.np_maze = np.array(self.maze, dtype=Cell)
