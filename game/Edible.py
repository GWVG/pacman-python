"""Abstract base class for collectible entities."""

from abc import ABC

import numpy as np

from game.Entity import Entity
from src import Config

from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from .World import World


class Edible(Entity, ABC):
    """Represent an entity that awards score when collected."""

    def __init__(
        self,
        pos: np.ndarray,
        hitbox_radius: float,
        score: int,
        config: Config,
    ) -> None:
        """Initialize a collectible entity with its score value."""

        super().__init__(pos, hitbox_radius, config)

        self.score = score

    def handle_hit(self, world: "World") -> None:
        """Award points and remove the collectible from the world."""

        world.score += self.score
        world.entities.remove(self)
