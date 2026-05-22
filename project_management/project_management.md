# Pac-Man — Project Management (current state)

## Team and ownership

| Member | Main ownership |
|---|---|
| `svan-den` | game engine layer (`game/`): entities, world update loop, maze integration, ghost/player behavior |
| `gvan-gom` | UI/application layer (`src/`): screens, state machine wiring, config/highscore modules, docs |

Integration decisions and cross-layer interfaces were handled jointly.

## Delivery approach used

Project work was split by layer to enable parallel progress:

- engine implementation in `game/`
- UI and application flow in `src/`
- periodic integration through shared contracts (`World.update/draw/on_key`, score/lives/state reads)

## What was actually delivered

### Core runtime

- Python 3.10 entrypoint in `pac-man.py`
- OpenCV-based main loop and input handling (`ScreenManager`)
- state-machine driven screen navigation (`ScreenFactory` + `transitions`)

### Gameplay and systems

- world simulation + entity update loop (`game/World.py`)
- configurable maze generation via assigned wheel package wrapper (`game/MazeGen.py`)
- player movement, ghost behavior, collision handling, score/life updates
- pause, cheat, highscore, save-name, and game-over screens

### Robustness features

- config parser with defaults, unknown-key warnings, duplicate-key detection, comment stripping
- highscore persistence with strict validation and non-crashing error handling

## Process summary

- iterative implementation in small batches
- frequent smoke testing via `make run`
- quality checks through lint and runtime verification
- documentation synchronized to code after refactors/bugfixes

## Risk handling used in practice

| Risk | Mitigation used |
|---|---|
| External maze package integration issues | isolated wrapper class (`MazeGen`) with explicit conversion to engine format |
| Config changes during defense | strict validation + default fallback + warning messages |
| Highscore file corruption | safe loading with entry-level validation and skip-on-error logic |
| Screen-flow regressions | centralized transitions in `ScreenFactory` instead of ad-hoc navigation |

## Final verification status

- application starts and runs through `make run`
- menu/game/pause/help/cheat/highscore/save/game-over flows are wired in state machine
- config/highscore modules handle malformed input without tracebacks

Known functional scope notes in current finished code:

- HUD timer is displayed, decremented, and used as a run-ending condition at `0`
- level progression is implemented on `WorldState.WON` with preserved score/lives and a new random seed per next level

## Documentation links

- Architecture detail: [`architecture.md`](architecture.md)
- Screen flow asset (copied into this folder):

![Screen Flow](screen_flow.jpg)
