from automaton_commons.i18n.Locale import Locale
from zzz_automaton.types.DailiesArea import DailiesArea


def test_ChoicesFollowTheDropdownOrder(monkeypatch):
    monkeypatch.setattr(Locale, "Get", staticmethod(lambda key: "text of " + key))

    assert DailiesArea.Choices() == [
        [DailiesArea.SIXTH_STREET, "text of area.sixthstreet"],
        [DailiesArea.WAIFEI, "text of area.waifei"],
        [DailiesArea.ROSCAELIFER, "text of area.roscaelifer"],
    ]
