"""A battle that never starts gets no input: the keys would land on whatever screen is there."""

import pytest

from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.battle.Battle import Battle
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.modes.NotoriousHunt import NotoriousHunt


@pytest.mark.parametrize("fight", [
    lambda: Battle.DoFarming(1, 1), lambda: Battle.DoBattleTrial(1), lambda: NotoriousHunt.DoNotoriousHunt(1, 1),
], ids=["farming", "battle trial", "notorious hunt"])
def test_ABattleThatNeverStartsGetsNoInput(monkeypatch, fight):
    def Unexpected(*args):
        pytest.fail("input without a battle")

    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))
    monkeypatch.setattr(LibBattle, "WaitingForIsInBattle", classmethod(lambda cls, *args: False))
    monkeypatch.setattr(LibBattle, "LockOnEnemy", classmethod(Unexpected))
    monkeypatch.setattr(NotoriousHunt, "GoToArena", classmethod(Unexpected))
    monkeypatch.setattr(BattleMaster, "GetPreBattleFn", classmethod(lambda cls: Unexpected))
    assert fight() is None
