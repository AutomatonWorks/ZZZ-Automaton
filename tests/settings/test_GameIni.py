import pytest

from zzz_automaton.Constants import BatteryDefaults, Coffee
from zzz_automaton.types.DailiesArea import DailiesArea
from zzz_automaton.utils.config import GameIni as GameIniModule
from zzz_automaton.utils.config.GameIni import GameIni


@pytest.fixture(autouse=True)
def quietLogger(monkeypatch):
    monkeypatch.setattr(GameIniModule.Logger, "Log", staticmethod(lambda *args, **kwargs: None))


@pytest.mark.parametrize("value, expected", [
    ("60", Coffee.ESPRESSO),
    ("80", Coffee.SPECIAL),
    ("7", Coffee.SPECIAL),
    ("abc", Coffee.SPECIAL),
    ("", Coffee.SPECIAL),
    (object(), Coffee.SPECIAL),
    (60, Coffee.ESPRESSO),
])
def test_ValidateCoffee(value, expected):
    assert GameIni.ValidateCoffee(value) == expected


@pytest.mark.parametrize("value, expected", [
    ("1", DailiesArea.SIXTH_STREET),
    ("2", DailiesArea.WAIFEI),
    ("3", DailiesArea.ROSCAELIFER),
    ("0", DailiesArea.SIXTH_STREET),
    ("4", DailiesArea.SIXTH_STREET),
    ("x", DailiesArea.SIXTH_STREET),
    ("2.9", DailiesArea.WAIFEI),
])
def test_ValidateDailiesArea(value, expected):
    assert GameIni.ValidateDailiesArea(value) == expected


@pytest.mark.parametrize("value, expected", [
    ("1", 1),
    ("9999", 9999),
    ("0", BatteryDefaults.AMOUNT),
    ("10000", BatteryDefaults.AMOUNT),
    ("none", BatteryDefaults.AMOUNT),
    ("0x50", 80),
])
def test_ValidateSavedBattery(value, expected):
    assert GameIni.ValidateSavedBattery(value) == expected


@pytest.mark.parametrize("value, expected", [
    ("1", 1),
    ("9", 9),
    ("0", 9),
    ("10", 9),
    ("junk", 9),
    ("3.9", 3),
])
def test_ValidateSavedNotoriousRuns(value, expected):
    assert GameIni.ValidateSavedNotoriousRuns(value) == expected


@pytest.mark.parametrize(("value", "expected"), [("2", 2), ("", 1)], ids=["inside-the-grid", "unset-means-first-tile"])
def test_ValidatePromoterKeepsTheVisibleGridOrTakesTheFirstTile(value, expected):
    assert GameIni.ValidatePromoter(value, 3, "promoter.row_out_of_range") == expected


def test_ValidatePromoterFailsLoudOutsideTheGrid(monkeypatch):
    monkeypatch.setattr(GameIniModule.Locale, "Get", staticmethod(lambda key: "{value} is not in 1 to {max}"))

    with pytest.raises(ValueError, match="7 is not in 1 to 6"):
        GameIni.ValidatePromoter("7", 6, "promoter.column_out_of_range")


@pytest.mark.parametrize("value, maxValue, expected", [
    ("0", None, 0),
    ("5", None, 5),
    ("5", 3, 0),
    ("3", 3, 3),
    ("-1", None, 0),
    ("abc", None, 0),
])
def test_ValidateTrainingTarget(value, maxValue, expected):
    assert GameIni.ValidateTrainingTarget(value, maxValue) == expected


@pytest.mark.parametrize("value, expected", [
    ("1", 1),
    ("20", 20),
    ("21", None),
    ("0", None),
])
def test_ValidateTeamPresetAcceptsOneToTwenty(monkeypatch, value, expected):
    alerts = []
    monkeypatch.setattr(GameIniModule.GuiBridge, "Alert", staticmethod(lambda message, title="": alerts.append(message)))

    assert GameIni.ValidateTeamPreset(value) == expected
    assert bool(alerts) == (expected is None)
