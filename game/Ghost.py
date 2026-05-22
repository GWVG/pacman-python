"""Ghost entity behavior, movement, and vulnerability states."""

import time
from enum import IntEnum
from typing import TYPE_CHECKING
import numpy as np
from transitions import Machine

from Cheats import Cheats
from game.Player import PlayerState
from game.Sprites import get_sprite
from src import Config
from game.Direction import Direction
from game.MovingEntity import MovingEntity

if TYPE_CHECKING:
    from .World import World


class GhostState(IntEnum):
    """Enumerate the ghost behavior states."""

    NORMAL = 0
    VULNERABLE = 1
    ANGERING = 2
    EATEN = 3


class Ghost(MovingEntity):
    """Represent a ghost that chases or flees from the player."""

    def __init__(self, pos, ghost_index: int, config: Config):
        """Initialize a ghost with its state machine and sprite index."""

        super().__init__(pos, hitbox_radius=0.3, speed=1, config=config)
        self.machine = Machine(
            model=self,
            states=list(iter(GhostState)),
            transitions=[
                {
                    "trigger": "make_vulnerable",
                    "source": [
                        GhostState.NORMAL,
                        GhostState.VULNERABLE,
                        GhostState.ANGERING,
                    ],
                    "dest": GhostState.VULNERABLE,
                    "after": "reset_vulnerability_timer",
                },
                {
                    "trigger": "proceed",
                    "source": GhostState.VULNERABLE,
                    "dest": GhostState.ANGERING,
                },
                {
                    "trigger": "proceed",
                    "source": GhostState.ANGERING,
                    "dest": GhostState.NORMAL,
                },
                {
                    "trigger": "eat",
                    "source": [GhostState.VULNERABLE, GhostState.ANGERING],
                    "dest": GhostState.EATEN,
                },
                {
                    "trigger": "respawn",
                    "source": GhostState.EATEN,
                    "dest": GhostState.NORMAL,
                },
            ],
            initial=GhostState.NORMAL,
            ignore_invalid_triggers=True,
        )

        self.ghost_index = ghost_index
        self.proceed_t = 0
        self.frozen = False

    def handle_hit(self, world: "World") -> None:
        """Apply collision effects between the ghost and the player."""

        if (
            self.state is GhostState.NORMAL
            and not self.config.cheats & Cheats.INVINCIBILITY
            and world.player.state is PlayerState.NORMAL
        ):
            world.lives = max(world.lives - 1, 0)
            world.player.die()
            world.freeze_ghosts()
        if self.state in (GhostState.VULNERABLE, GhostState.ANGERING):
            self.eat()
            world.score += self.config.pts_ghost

    def pathfind(self, world: "World") -> Direction:
        """Choose the next movement direction for the ghost."""

        def freeze_pos(pos: np.ndarray) -> tuple[int, int]:
            return round(pos[0]), round(pos[1])

        def heuristic(pos: tuple[int, int]) -> float:
            # manhattan distance
            pos = np.array(pos)
            return abs(pos - end).sum()

        if self.state is GhostState.EATEN:
            end = freeze_pos(self.origin)
        elif self.state in (GhostState.VULNERABLE, GhostState.ANGERING):
            possible_directions = [
                direction
                for direction in Direction.iter()
                if not world._is_looking_at_wall(
                    self.pos.astype(int), direction
                )
            ]
            possible_directions.sort(
                key=lambda d: np.linalg.norm(
                    (self.pos + d) - world.player.pos
                ),
                reverse=True,
            )
            return possible_directions[0]
        else:
            end = freeze_pos(world.player.pos)

        start = freeze_pos(self.pos)

        g_scores = {start: 0}
        f_scores = {start: heuristic(start)}
        prev_nodes = {}

        open_set = {start}
        closed_set = set()

        while open_set:
            current = min(
                open_set, key=lambda pos: f_scores.get(pos, float('inf'))
            )

            if current == end:
                while prev_nodes.get(current, start) != start:
                    current = prev_nodes[current]

                return Direction(np.array(current) - np.array(start))

            current_pos = np.array(current)
            closed_set.add(current)
            open_set.remove(current)

            for direction in Direction.iter():
                if world._is_looking_at_wall(current_pos, direction):
                    continue
                neighbor_pos = current_pos + direction
                neighbor = freeze_pos(neighbor_pos)
                if neighbor in closed_set:
                    continue

                tentative_g_score = g_scores[current] + 1
                if tentative_g_score < g_scores.get(neighbor, float('inf')):
                    prev_nodes[neighbor] = current
                    g_scores[neighbor] = tentative_g_score
                    f_scores[neighbor] = tentative_g_score + heuristic(
                        neighbor
                    )

                    open_set.add(neighbor)

        raise Exception("Pathfinding failed")

    def reset_vulnerability_timer(self):
        """Restart the timer that advances vulnerability states."""

        self.proceed_t = time.time() + 8

    def update(self, world, last_frame_t: float) -> None:
        """Advance ghost movement and timed state transitions."""

        if not (self.frozen or self.config.cheats & Cheats.GHOST_FREEZE):
            super().update(world, last_frame_t)
        if (
            self.state in (GhostState.VULNERABLE, GhostState.ANGERING)
            and self.proceed_t < time.time()
        ):
            self.proceed()
            self.proceed_t += 3

    def _finish_animation(self, world) -> None:
        """Select a new direction after completing a movement step."""

        self.direction = Direction(self.pathfind(world))
        if not self.direction.any() and self.state is GhostState.EATEN:
            self.respawn()
            self.direction = self.pathfind(world)

        super()._finish_animation(world)

    def return_sprite(self):
        """Return the current ghost sprite for its state and direction."""

        animation_frame = (self.frame_index >> 3) & 0b1
        if self.state is not GhostState.EATEN:
            sprite_index = 2 * self.direction.index + animation_frame
        else:
            sprite_index = self.direction.index

        sprite_line = {
            GhostState.NORMAL: np.array((4, 651 + self.ghost_index * 50)),
            GhostState.EATEN: np.array((254, 301)),
            GhostState.VULNERABLE: np.array((554, 1)),
            GhostState.ANGERING: np.array((554, 1)),
        }

        angering = (
            self.state is GhostState.ANGERING
        ) and self.frame_index & 0b10000 == 0

        sprite_origin = sprite_line.get(
            self.state, sprite_line[GhostState.NORMAL]
        ) + np.array((50 * sprite_index, angering * 50))

        if not self.frozen:
            self.frame_index += 1

        return get_sprite(*sprite_origin, 35, 35)

    def reset(self) -> None:
        """Reset the ghost to its spawn state."""

        super().reset()
        self.state = GhostState.NORMAL

    def freeze(self) -> None:
        """Stop the ghost in place."""

        self.frozen = True

    def unfreeze(self) -> None:
        """Resume ghost movement and restore its spawn state if needed."""

        if self.frozen:
            self.reset()
        self.frozen = False
