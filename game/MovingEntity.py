"""Abstract movement support for animated world entities."""

from abc import ABC
from typing import TYPE_CHECKING
import numpy as np
import time

from game.Entity import Entity
from .Direction import Direction
from src import Config

if TYPE_CHECKING:
    from .World import World


class MovingEntity(Entity, ABC):
    """Extend entities with tile-based movement and animation."""

    direction: Direction
    destination: np.ndarray
    speed: float

    def __init__(
        self,
        pos: np.ndarray,
        hitbox_radius: float,
        speed: float,
        config: Config,
    ) -> None:
        """Initialize movement state for a moving entity."""

        self.origin = pos.copy()

        super().__init__(pos, hitbox_radius, config)

        self.speed = speed
        self.direction = Direction((1, 0))
        self.destination = self.pos.copy()

    def _is_animation_done(self) -> bool:
        """Return whether the entity has reached its current destination."""

        delta = self.destination - self.pos
        norm = np.linalg.norm(delta)
        if norm == 0:
            return True

        delta_direction = delta / norm

        if (delta_direction == self.direction).all():
            # still moving towards the destination
            return False

        # passed the destination
        self.pos = self.destination.astype(float)
        return True

    def _finish_animation(self, world: "World") -> None:
        """Advance the entity to its next target tile."""

        self.destination = self.pos + self.direction

    def update(self, world: "World", last_frame_t: float) -> None:
        """Move the entity according to its speed and direction."""

        dt = time.time() - last_frame_t
        self.pos += (self.direction * self.speed * dt).astype(float)
        if self._is_animation_done():
            self._finish_animation(world)

    def reset(self) -> None:
        """Restore the entity to its spawn position and direction."""

        self.pos = self.origin.astype(float)
        self.direction = Direction((1, 0))
        self.destination = self.pos.copy()
