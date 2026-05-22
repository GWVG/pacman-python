"""Power-pellet collectible implementation."""

import numpy as np

from game.Sprites import get_sprite
from src import Config
from game.Edible import Edible

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .World import World


class SuperPacGum(Edible):
    """Represent a power pellet that weakens ghosts."""

    def __init__(self, pos: np.ndarray, config: Config):
        """Initialize a super pac-gum."""

        super().__init__(
            pos, hitbox_radius=0.3, score=config.pts_super, config=config
        )

    def handle_hit(self, world: "World") -> None:
        """Award points and make every ghost vulnerable."""

        super().handle_hit(world)

        world.make_ghost_vulnerable()

    def update(self, world: "World", last_frame_t: float) -> None:
        """Keep the super pac-gum static between frames."""

        pass

    def return_sprite(self) -> np.ndarray:
        """Return the sprite for a super pac-gum."""

        return get_sprite(250, 598, 43, 43)
