"""Standard pac-gum collectible implementation."""

import numpy as np
from typing import TYPE_CHECKING

from Cheats import Cheats
from game.Sprites import get_sprite
from game.Edible import Edible
from src import Config

if TYPE_CHECKING:
    from .World import World


class PacGum(Edible):
    """Represent a regular pac-gum collectible."""

    def __init__(self, pos: np.ndarray, config: Config) -> None:
        """Initialize a regular pac-gum."""

        super().__init__(
            pos, hitbox_radius=0.1, score=config.pts_pacgum, config=config
        )

        # self.frame_index = random.randrange(0, 2)

    def return_sprite(self) -> np.ndarray:
        """Return the sprite for a regular pac-gum."""

        # if random.random() < 0.001:
        #     self.frame_index += 1
        # if self.frame_index & 0b1:
        #     return get_sprite(261, 409, 20, 20)
        return get_sprite(221, 403, 20, 20)

    def update(self, world: "World", last_frame_t: float) -> None:
        """Adjust the pac-gum pickup radius when cheats are active."""

        if self.config.cheats & Cheats.GUM_MAGNET:
            self.hitbox_radius = 3
        else:
            self.hitbox_radius = 0.1
