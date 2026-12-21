from types import SimpleNamespace

import pytest

from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.battle import LibBattle as LibBattleModule
from zzz_automaton.battle.LibBattle import LibBattle


@pytest.fixture
def game(monkeypatch):
    """A fake fight: the ult button is ready until a Q that is not eaten goes off, then the cutscene hides the HUD."""
    state = {"now": 0, "presses": 0, "eaten": 0, "ready": True}
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))
    monkeypatch.setattr(LibBattleModule, "TickCount", lambda: state["now"])

    def Sleep(ms):
        state["now"] += ms
    monkeypatch.setattr(LibBattleModule, "Sleep", Sleep)

    def SendKey(key, delay=0):
        state["presses"] += 1
        if state["presses"] > state["eaten"]:
            state["ready"] = False
    monkeypatch.setattr(LibBattleModule, "SendKey", SendKey)
    monkeypatch.setattr(LibBattleModule, "Key", SimpleNamespace(Ultimate="q"))
    monkeypatch.setattr(LibBattle.ULT_BUTTON, "Wait", lambda timeout, variation, log: state["ready"])
    monkeypatch.setattr(LibBattle, "IsInBattle", classmethod(lambda cls, timeout: state["ready"]))
    monkeypatch.setattr(LibBattle, "WaitingForIsInBattle", classmethod(lambda cls, timeout=1000, wait=30000: True))
    return state


def test_ult_not_ready_presses_nothing(game):
    game["ready"] = False
    assert LibBattle.DoUlt("YSG") is False
    assert game["presses"] == 0


def test_ult_that_goes_off_is_pressed_once(game):
    assert LibBattle.DoUlt("YSG") is True
    assert game["presses"] == 1


def test_eaten_q_is_pressed_again(game):
    game["eaten"] = 1
    assert LibBattle.DoUlt("YSG") is True
    assert game["presses"] == 2


def test_ult_that_never_goes_off_gives_up(game):
    game["eaten"] = 99
    assert LibBattle.DoUlt("YSG") is False
    assert game["presses"] == LibBattle.ULT_TRIES
