from zzz_automaton.types import DailiesArea as DailiesAreaModule
from zzz_automaton.types.DailiesArea import DailiesArea


def test_MaxIsTheHighestAreaId():
    assert DailiesArea.Max() == 3
    assert DailiesArea.Max() == DailiesArea.ROSCAELIFER


def test_ChoicesFollowTheDropdownOrder(monkeypatch):
    monkeypatch.setattr(DailiesAreaModule.Locale, "Get", staticmethod(lambda key: "text of " + key))

    assert DailiesArea.Choices() == [
        [DailiesArea.SIXTH_STREET, "text of area.sixthstreet"],
        [DailiesArea.WAIFEI, "text of area.waifei"],
        [DailiesArea.ROSCAELIFER, "text of area.roscaelifer"],
    ]
