from automaton_commons.screen.navigation.ScreenKeys import ScreenKeys
from automaton_commons.utils.macros.BasicAutoCore import BasicAutoCore
from automaton_commons.utils.macros.MacroStack import MacroStack
from yorha import Hotkey
from zzz_automaton.battle.Battle import Battle
from zzz_automaton.ui_navigation.Navigation import Back


class ContextSuite:

    lastState: dict[str, str] = {}

    @classmethod
    def Register(cls, key: str, conditionFn, actionFn) -> None:
        enabled = "On" if (BasicAutoCore.ContextActionOn and conditionFn()) else "Off"
        if cls.lastState.get(key, "") == enabled:
            return
        cls.lastState[key] = enabled
        Hotkey(key, actionFn, enabled)

    # One battle check per tick, a single read: AHK's 20 ms timeout polled the screen for all of it outside a
    # battle, and the next tick is only 200 ms away.
    # Paused while a macro runs: here the timer runs alongside the macro (AHK took turns on one thread), and its
    # screen reads took CPU from the macro's pixel waits and OCR.
    @staticmethod
    def ConfigureAllBindings() -> None:
        if MacroStack.Running():
            ScreenKeys.Disable()
            return
        inBattle = Battle.IsInBattle(1)
        if inBattle:
            ScreenKeys.Disable()
        else:
            ScreenKeys.Refresh()
        contextHotkey = BasicAutoCore.ContextActionHotkey()
        if contextHotkey == "":
            return
        ContextSuite.Register(contextHotkey,
                              lambda: not inBattle,
                              lambda *_: Back.Once())
