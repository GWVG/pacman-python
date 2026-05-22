import numpy as np

from typing import TYPE_CHECKING

from game.MovingEntity import MovingEntity
from src import Config

if TYPE_CHECKING:
    from game.World import World

class Ghost(MovingEntity):
    def __init__(self, pos: np.ndarray, ghost_index: int,
                 config: "Config") -> None:
        ...

    def return_sprite(self) -> np.ndarray:
        ...

    def handle_hit(self, world: "World") -> None:
        ...

    def make_vulnerable(self) -> bool:
        ...

    def proceed(self) -> bool:
        ...

    def eat(self) -> bool:
        ...

    def respawn(self) -> bool:
        ...

    def unfreeze(self) -> None:
        ...

    def freeze(self) -> None:
        ...
