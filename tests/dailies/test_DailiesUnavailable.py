"""An errand whose Go gets "Not yet available": dropped from the run when it can be turned off, an error otherwise."""

import pytest

from zzz_automaton.dailies.Dailies import Dailies
from zzz_automaton.dailies.LibDailies import DailyDescriptor


def test_UnavailableErrandIsTurnedOffAndDropped():
    turnedOff = []
    temple = DailyDescriptor("waifei.temple", lambda: None, False, lambda: turnedOff.append(True))
    coffee = DailyDescriptor("waifei.coffee", lambda: None, True)
    areaDailies = [coffee, temple]
    Dailies._DropUnavailable(temple, areaDailies)
    assert turnedOff == [True]
    assert areaDailies == [coffee]


def test_UnavailableErrandThatCannotBeTurnedOffIsAnError():
    coffee = DailyDescriptor("waifei.coffee", lambda: None, True)
    with pytest.raises(RuntimeError, match="waifei.coffee"):
        Dailies._DropUnavailable(coffee, [coffee])
