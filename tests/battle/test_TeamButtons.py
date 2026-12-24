import pytest

from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.gui import MacroMenu


@pytest.mark.parametrize(("mindscape", "tooltip"), [(0, "Sunna - Zhao - YSG"), (1, "YSG - Zhao - Sunna")])
def test_TooltipFollowsThePortraits(monkeypatch, mindscape, tooltip):
    monkeypatch.setattr(LibBattle, "SetCharacterMindScape", staticmethod(lambda name: mindscape))
    button = MacroMenu._TeamButton("ysg_zhao_sunna", "YSG-Zhao-Sunna", Team.YSG2)
    charOrder = BattleMaster.GetCallbacksFor(Team.YSG2)["charOrder"]
    assert button["tooltip"]() == tooltip
    assert button["portraits"]() == [agent["image"] for agent in BattleMaster.TeamAgents(charOrder)]
