# Pac-Man — Architecture (current code)

## Overview

The project is split into two main layers:

- `src/`: UI, screen state machine, input loop, config/highscore handling
- `game/`: maze-backed world simulation and entity logic

Entrypoint is `pac-man.py`: it validates CLI args, loads config/highscores, creates `ScreenManager`, and starts the loop.

## High-level module map

```text
pac-man.py
  ├── src.config.load_config()
  ├── src.highscore.HighscoreManager
  └── src.screen_manager.ScreenManager
        └── src.screen_factory.ScreenFactory (transitions state machine)
              ├── menu / help / highscore / pause / cheat / quit_confirm
              ├── game_over / save
              └── game.GameScreen
                    └── game.World
                          ├── game.MazeGen (external wheel wrapper)
                          ├── game.Player
                          ├── game.Ghost x4
                          └── PacGum / SuperPacGum entities
```

## Screen system

`ScreenManager` owns:

- the current screen instance
- the OpenCV loop (`waitKeyEx`, draw, update)
- mouse dispatch to screen instances
- navigation via `go_to()` and `go_back()` through `ScreenFactory`

All screens derive from `src.screen_manager.Screen` and implement:

- `draw(frame)`
- `calc(dt)`
- `controls(key)`

## State machine (source of truth: `src/screen_factory.py`)

States:

- `menu`, `game`, `pause`, `highscore`, `help`, `cheat`, `quit_confirm`, `game_over`, `save`

Configured transitions:

| Trigger | Source | Destination |
|---|---|---|
| `menu` | `*` | `menu` |
| `game` | `menu`, `pause`, `cheat`, `game_over`, `highscore` | `game` |
| `pause` | `game`, `cheat` | `pause` |
| `pause` | `quit_confirm` | `pause` |
| `highscore` | `menu`, `save` | `highscore` |
| `help` | `menu`, `pause` | `help` |
| `pause` | `help` | `pause` |
| `cheat` | `pause` | `cheat` |
| `quit_confirm` | `pause` | `quit_confirm` |
| `game_over` | `game` | `game_over` |
| `save` | `game` | `save` |

`go_back()` resolves from `previous_state` (stored before each transition) and maps back to `menu`, `pause`, or `game` depending on origin.

## Game runtime architecture

`GameScreen` responsibilities (`src/screens/game.py`):

- creates and owns `World`
- keeps HUD state (`score`, `lives`, `level`, `time_remaining`)
- processes input (movement + pause)
- detects cheat code strings from key buffer
- handles life-loss respawn sequencing after player death animation
- handles end transition: `save` if top-10 and not cheated, else `game_over`

`World` responsibilities (`game/World.py`):

- holds maze + entities
- updates all entities
- performs collision checks
- applies score/life changes
- tracks world state (`PLAYING`, `WON`, `LOST`)
- renders static maze + dynamic entity sprites

### Important behavior notes from current code

- timer is shown and decremented in HUD; when it reaches `0`, the run transitions to save/game-over flow (same eligibility rules as other run endings)
- when `WorldState.WON` is reached, `GameScreen` advances to the next level, increments the HUD level counter, generates a new random maze seed, and preserves score/lives

## Maze integration

`game/MazeGen.py` wraps the assigned wheel package:

- class extends `mazegenerator.mazegenerator.MazeGenerator`
- `perfect=False` is set in constructor
- generation output is converted into `np.ndarray` (`dtype=Cell`) and consumed by `World`

## Config and highscore architecture

`src/config.py`:

- comment-tolerant JSON loading (`#`, `//`, `/*...*/`)
- duplicate-key detection
- strict field parsing with defaults
- width/height clamping to bounds from `src/constants.py`

`src/highscore.py`:

- robust load/save with warnings on file errors
- strict validation for name/score
- top-10 retention with tie handling at rank 10

## Ownership split (as implemented)

| Area | Primary owner |
|---|---|
| `game/` engine layer | svan-den |
| `src/` UI + config/highscore layer | gvan-gom |
| integration + final behavior decisions | shared |

## Screen flow diagram

The finalized flow image is stored in this directory:

![Screen Flow](screen_flow.jpg)
