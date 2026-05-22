"""Screen creation and transition state machine."""

from __future__ import annotations

from typing import TYPE_CHECKING, Callable

from transitions import Machine

from src.screens.cheat import CheatScreen
from src.screens.game import GameScreen
from src.screens.game_over import GameOverScreen
from src.screens.help import HelpScreen
from src.screens.highscore import HighscoreScreen
from src.screens.menu import MenuScreen
from src.screens.pause import PauseScreen
from src.screens.quit_confirm import QuitConfirmScreen
from src.screens.save import SaveScreen

if TYPE_CHECKING:
    from src.screen_manager import ScreenManager


class ScreenFactory:
    """Own the screen state machine and instantiate target screens."""

    state: str

    states = [
        "menu",
        "game",
        "pause",
        "highscore",
        "help",
        "cheat",
        "quit_confirm",
        "game_over",
        "save",
    ]

    screen_transitions: list[dict] = [
        {"trigger": "menu", "source": "*", "dest": "menu"},
        {
            "trigger": "game",
            "source": ["menu", "pause", "cheat", "game_over", "highscore"],
            "dest": "game",
        },
        {
            "trigger": "pause",
            "source": ["game", "cheat"],
            "dest": "pause",
        },
        {
            "trigger": "pause",
            "source": "quit_confirm",
            "dest": "pause",
        },
        {
            "trigger": "highscore",
            "source": ["menu", "save"],
            "dest": "highscore",
        },
        {
            "trigger": "help",
            "source": ["menu", "pause"],
            "dest": "help",
        },
        {"trigger": "pause", "source": "help", "dest": "pause"},
        {"trigger": "cheat", "source": "pause", "dest": "cheat"},
        {
            "trigger": "quit_confirm",
            "source": "pause",
            "dest": "quit_confirm",
        },
        {
            "trigger": "game_over",
            "source": "game",
            "dest": "game_over",
        },
        {"trigger": "save", "source": "game", "dest": "save"},
    ]

    def __init__(self, manager: ScreenManager) -> None:
        """Initialize the screen factory and transition machine."""
        self.manager = manager
        self.machine = Machine(
            model=self,
            states=self.states,
            transitions=self.screen_transitions,
            initial="menu",
            ignore_invalid_triggers=True,
            before_state_change="_save_previous",
        )
        self.previous_state: str | None = None

    def go_to(self, trigger_name: str) -> bool:
        """Fire one configured state-machine trigger safely."""
        event = self.machine.events.get(trigger_name)
        if event is None:
            return False
        return bool(event.trigger(self))

    def go_back(self) -> bool:
        """Return to the previous state when possible."""
        trigger_map: dict[str, Callable[[], bool]] = {
            "menu": lambda: self.go_to("menu"),
            "pause": lambda: self.go_to("pause"),
            "game": lambda: self.go_to("game"),
            "quit_confirm": lambda: self.go_to("pause"),
        }
        trigger = trigger_map.get(
            self.previous_state or "menu",
            lambda: self.go_to("menu"),
        )
        return trigger()

    def _save_previous(self) -> None:
        """Store previous state before each transition."""
        try:
            current_state = self.state
        except AttributeError:
            return
        if isinstance(current_state, str):
            self.previous_state = current_state

    def on_enter_menu(self) -> None:
        """Create and activate the menu screen."""
        self.manager.set_screen(MenuScreen(self.manager))

    def on_enter_game(self) -> None:
        """Create and activate the game screen."""
        if (
            self.previous_state in {"pause", "cheat"}
            and self.manager.game_screen is not None
        ):
            self.manager.set_screen(self.manager.game_screen)
            return

        game_screen = GameScreen(self.manager)
        self.manager.game_screen = game_screen
        self.manager.set_screen(game_screen)

    def on_enter_pause(self) -> None:
        """Create and activate the pause screen."""
        if self.manager.game_screen is None:
            self.manager.warn(
                "Cannot open pause screen without an active game."
            )
            return

        self.manager.set_screen(
            PauseScreen(self.manager, self.manager.game_screen)
        )

    def on_enter_highscore(self) -> None:
        """Create and activate the highscore screen."""
        self.manager.set_screen(HighscoreScreen(self.manager))

    def on_enter_help(self) -> None:
        """Create and activate the help screen."""
        self.manager.set_screen(HelpScreen(self.manager))

    def on_enter_cheat(self) -> None:
        """Create and activate the cheat screen."""
        if self.manager.game_screen is None:
            self.manager.warn(
                "Cannot open cheat screen without an active game."
            )
            return

        self.manager.set_screen(
            CheatScreen(self.manager, self.manager.game_screen)
        )

    def on_enter_quit_confirm(self) -> None:
        """Create and activate the quit confirmation screen."""
        self.manager.set_screen(QuitConfirmScreen(self.manager))

    def on_enter_game_over(self) -> None:
        """Create and activate the game-over screen."""
        self.manager.set_screen(GameOverScreen(self.manager))

    def on_enter_save(self) -> None:
        """Create and activate the save-name screen."""
        self.manager.set_screen(SaveScreen(self.manager))
