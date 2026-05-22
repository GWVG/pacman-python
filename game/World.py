"""Gameplay world orchestration for the Pac-Man engine."""

from enum import IntEnum, auto
from typing import Optional, cast

import cv2
import numpy as np

from game.Sprites import get_sprite
from src import Config, constants
from .Cell import Cell
from .Direction import Direction
from .Entity import Entity
from .Ghost import Ghost
from .MazeGen import MazeGen
from .PacGum import PacGum
from .Player import Player
from .SuperPacGum import SuperPacGum
from .pos import new_pos
from .Edible import Edible
from Cheats import Cheats


class WorldState(IntEnum):
    """Enumerate the high-level state of the current world."""

    PLAYING = auto()
    WON = auto()
    LOST = auto()


class World:
    """Own the maze, entities, score state, and world updates."""

    maze: np.ndarray
    entities: list[Entity]
    ghosts: list[Ghost]
    player: Player
    score: int
    lives: int

    static_canvas: Optional[np.ndarray]

    def __init__(
        self,
        mazegen: MazeGen,
        config: Config,
        score: int = 0,
        lives: int = -1,
    ) -> None:
        """Initialize a world from a maze generator and runtime config."""

        self.config = config
        self.maze = mazegen.np_maze
        self.populate()

        self.score = score
        self.lives = lives if lives >= 0 else config.lives

        self.static_canvas = None

        self.state = WorldState.PLAYING

        # self

    def populate(self) -> None:
        """Populate the world with collectibles, ghosts, and the player."""

        self.entities = list()
        max_x = self.maze.shape[1] - 1
        max_y = self.maze.shape[0] - 1

        player_pos = self._determine_center()

        self.entities.append(SuperPacGum(new_pos(0, 0), self.config))
        self.entities.append(SuperPacGum(new_pos(max_x, 0), self.config))
        self.entities.append(SuperPacGum(new_pos(0, max_y), self.config))
        self.entities.append(SuperPacGum(new_pos(max_x, max_y), self.config))

        for j in range(self.maze.shape[0]):
            for i in range(self.maze.shape[1]):
                if (
                    self.maze[j, i] == Cell.FULL
                    or (np.array((i, j)) == player_pos).all()
                ):
                    continue
                if (i == 0 and (j == 0 or j == max_y)) or (
                    i == max_x and (j == 0 or j == max_y)
                ):
                    continue

                self.entities.append(PacGum(new_pos(i, j), self.config))

        self.ghosts = [
            Ghost(new_pos(1, 0), 0, self.config),
            Ghost(new_pos(max_x, 1), 1, self.config),
            Ghost(new_pos(max_x - 1, max_y), 2, self.config),
            Ghost(new_pos(0, max_y - 1), 3, self.config),
        ]
        self.entities.extend(self.ghosts)

        self.player = Player(player_pos, self.config)
        self.entities.append(self.player)

    def update(self, last_frame_t: float) -> None:
        """Advance every entity and refresh the world outcome state."""

        if self.config.cheats & Cheats.EXTRA_LIVES:
            self.lives = min(self.lives + 1, self.config.lives)
            self.config.cheats &= ~Cheats.EXTRA_LIVES

        for entity in self.entities:
            entity.update(self, last_frame_t)

        for entity in self.entities:
            if entity is self.player:
                continue

            if entity.is_hit(self.player):
                entity.handle_hit(self)

        if self.lives <= 0:
            self.state = WorldState.LOST
        elif not any(isinstance(entity, Edible) for entity in self.entities):
            self.state = WorldState.WON
        elif self.config.cheats & Cheats.LEVEL_SKIP:
            self.state = WorldState.WON
            self.config.cheats &= ~Cheats.LEVEL_SKIP

    def _is_looking_at_wall(
        self, pos: np.ndarray, direction: Direction
    ) -> bool:
        """Return whether moving from a cell hits a wall."""

        cell = self.maze[pos[1], pos[0]]
        return bool(cell & direction.cell_wall)

    def _determine_center(self) -> np.ndarray:
        """Return the center tile of the maze play area."""

        min_logo = self.maze.shape
        max_logo = new_pos(0, 0)
        for j in range(self.maze.shape[0]):
            for i in range(self.maze.shape[1]):
                if self.maze[j, i] == Cell.FULL:
                    pos = new_pos(i, j)
                    min_logo = np.minimum(min_logo, pos)
                    max_logo = np.maximum(max_logo, pos)

        return cast(np.ndarray, ((min_logo + max_logo) / 2).astype(int))

    def draw(self, canvas: np.ndarray) -> None:
        """Draw the current world onto the provided canvas."""

        if self.static_canvas is None:
            self._draw_static(canvas)

        assert self.static_canvas is not None
        canvas[:] = self.static_canvas[:, :, :3]

        self._draw_dynamic(canvas)

    def _draw_static(self, canvas: np.ndarray) -> None:
        """Render the static maze layer once and cache it."""

        self.static_canvas = np.zeros(
            (canvas.shape[0], canvas.shape[1], 4), dtype=np.uint8
        )
        for j in range(self.maze.shape[0]):
            for i in range(self.maze.shape[1]):
                i_cell = self.maze[j, i] ^ 0b1111
                wall_sprite = get_sprite(939, i_cell * 37, 37, 37)

                self.static_canvas[
                    j * 37:(j + 1) * 37, i * 37:(i + 1) * 37
                ] = wall_sprite

    def _draw_dynamic(self, canvas: np.ndarray) -> None:
        """Render the moving and collectible entities onto the canvas."""

        for entity in self.entities:
            sprite = entity.return_sprite()
            if sprite is None:
                continue

            # resize sprite and blit it to the canvas
            x = int(entity.pos[0] * 37) + 9
            y = int(entity.pos[1] * 37) + 9
            sprite = cv2.resize(sprite, (19, 19))
            mask = sprite[:, :, 3] > 0
            canvas[y:y + 19, x:x + 19, :][mask] = sprite[:, :, :3][mask]

    def on_key(self, key: int) -> None:
        """Forward directional input to the player."""

        if key == constants.ARROW_UP:
            self.player.set_desired_direction(Direction((0, -1)), self)
        elif key == constants.ARROW_DOWN:
            self.player.set_desired_direction(Direction((0, 1)), self)
        elif key == constants.ARROW_LEFT:
            self.player.set_desired_direction(Direction((-1, 0)), self)
        elif key == constants.ARROW_RIGHT:
            self.player.set_desired_direction(Direction((1, 0)), self)

    def make_ghost_vulnerable(self) -> None:
        """Make every ghost vulnerable."""

        for ghost in self.ghosts:
            ghost.make_vulnerable()

    def freeze_ghosts(self) -> None:
        """Freeze every ghost in place."""

        for ghost in self.ghosts:
            ghost.freeze()

    def unfreeze_ghosts(self) -> None:
        """Unfreeze every ghost."""

        for ghost in self.ghosts:
            ghost.unfreeze()
