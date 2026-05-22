"""Player entity state and movement behavior."""

from enum import IntEnum, auto
import numpy as np
from transitions import Machine

from Cheats import Cheats
from game.Sprites import get_sprite
from game.MovingEntity import MovingEntity
from .Direction import Direction


class PlayerState(IntEnum):
    """Enumerate the player's gameplay states."""

    NORMAL = auto()
    DYING = auto()
    RESPAWNED = auto()


class Player(MovingEntity):
    """Represent the controllable Pac-Man entity."""

    desired_direction: Direction
    state: PlayerState

    def __init__(self, pos, config):
        """Initialize the player state machine and movement state."""

        super().__init__(pos, hitbox_radius=0.3, speed=5, config=config)

        self.machine = Machine(
            model=self,
            states=list(iter(PlayerState)),
            transitions=[
                {
                    "trigger": "die",
                    "source": PlayerState.NORMAL,
                    "dest": PlayerState.DYING,
                    "after": "died",
                },
                {
                    "trigger": "respawn",
                    "source": PlayerState.DYING,
                    "dest": PlayerState.RESPAWNED,
                    "after": "reset",
                },
                {
                    "trigger": "respawned",
                    "source": PlayerState.RESPAWNED,
                    "dest": PlayerState.NORMAL,
                },
            ],
            initial=PlayerState.NORMAL,
            ignore_invalid_triggers=True,
        )

        self.desired_direction = Direction((0, 0))

    def set_desired_direction(self, new_desired_direction, world):
        """Store the requested direction and apply it when possible."""

        self.desired_direction = new_desired_direction
        self._reevaluate_direction(world)

    def _finish_animation(self, world) -> None:
        """Reevaluate movement after finishing a tile transition."""

        self._reevaluate_direction(world)

    def died(self):
        """Reset the death animation to its first frame."""

        self.frame_index = 0

    def _reevaluate_direction(self, world):
        """Update the current direction according to player input."""

        direction = self.direction
        grid_pos = np.round(self.pos).astype(int)
        # change direction axis only if pos is on grid
        # change only if desired direction is not blocked by a wall
        if (
            (grid_pos == self.pos).all()
            or direction.axis == self.desired_direction.axis
        ) and not world._is_looking_at_wall(grid_pos, self.desired_direction):
            direction = self.desired_direction

        if world._is_looking_at_wall(grid_pos, direction):
            return

        if direction.any() and (grid_pos == self.pos).all():
            self.direction = direction
            self.destination = grid_pos + self.direction

    def return_sprite(self):
        """Return the current player sprite for the active state."""

        if self.state is PlayerState.NORMAL:
            animation_frame = [0, 1, 2, 1][(self.frame_index >> 3) & 0b11]
            sprite_index = 3 * self.direction.index + animation_frame

            sprite_origin = np.array((4 + 50 * sprite_index, 851))

            sprite = get_sprite(*sprite_origin, 35, 35)
        else:
            sprite_index = min(self.frame_index >> 1, 11)
            sprite = get_sprite(4 + 50 * sprite_index, 351, 35, 35)
            if self.frame_index == 40:
                self.respawn()
        self.frame_index += 1

        return sprite

    def handle_hit(self, world):
        """Ignore hits handled from the opposing entity side."""

        pass

    def update(self, world, last_frame_t):
        """Advance the player animation and movement state."""

        if self.state is PlayerState.RESPAWNED:
            self.respawned()
            world.unfreeze_ghosts()

        if self.config.cheats & Cheats.SUPER_SPEED:
            self.speed = 10
        else:
            self.speed = 5

        super().update(world, last_frame_t)
