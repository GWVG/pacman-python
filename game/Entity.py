"""Abstract base types for all world entities."""

from abc import ABC, abstractmethod
import numpy as np
from typing import TYPE_CHECKING

from src import Config

if TYPE_CHECKING:
    from .World import World


class Entity(ABC):
    """Define the shared interface for world entities."""

    def __init__(
        self, pos: np.ndarray, hitbox_radius: float, config: Config
    ) -> None:
        """Initialize a world entity with position and collision data."""

        self.pos = pos.astype(float)
        self.hitbox_radius = hitbox_radius

        self.config = config

        self.frame_index = 0

    def is_hit(self, other: "Entity") -> bool:
        """Return whether this entity overlaps another entity."""

        distance = np.linalg.norm(self.pos - other.pos)
        return bool(distance < self.hitbox_radius + other.hitbox_radius)

    @abstractmethod
    def handle_hit(self, world: "World") -> None:
        """React to a collision with the player."""

        ...

    @abstractmethod
    def return_sprite(self) -> np.ndarray:
        """Return the sprite used to draw the entity."""

        ...

    @abstractmethod
    def update(self, world: "World", last_frame_t: float) -> None:
        """Advance the entity state for the current frame."""

        ...
