from typing import TYPE_CHECKING

import numpy as np

from game.Direction import Direction
from game.MovingEntity import MovingEntity
from src import Config

if TYPE_CHECKING:
    from game.World import World


class Player(MovingEntity):
    def __init__(self, pos: np.ndarray, config: "Config") -> None:
        ...

    def die(self) -> bool:
        ...

    def respawn(self) -> bool:
        ...

    def respawned(self) -> bool:
        ...

    def return_sprite(self) -> np.ndarray:
        ...

    def handle_hit(self, world: "World") -> None:
        ...

    def set_desired_direction(self, new_desired_direction: "Direction",
                              world: "World") -> None:
        ...
