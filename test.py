"""Run a minimal manual gameplay test loop."""

import time

import cv2
import numpy as np

import game.World
from src import Config
from game.MazeGen import MazeGen

if __name__ == "__main__":
    mazegen = MazeGen(20, 10)
    world = game.World.World(mazegen, Config())

    canvas = np.zeros((10 * 37, 20 * 37, 3), dtype=np.uint8)
    last_frame_t = time.time()
    while True:
        world.update(last_frame_t)
        last_frame_t = time.time()

        world.draw(canvas)
        cv2.imshow("Pacman", canvas)
        key = cv2.waitKeyEx(1)
        if key == ord("q"):
            break
        if key != -1:
            world.on_key(key)

    cv2.destroyAllWindows()
