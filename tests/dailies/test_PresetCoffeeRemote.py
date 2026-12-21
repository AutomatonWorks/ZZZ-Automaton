"""The preset coffee goes out to the manager beside the preset stage; the account form has no row for it."""

from zzz_automaton.gui import GameConf


def test_ThePresetCoffeeIsOfferedWithTheDailyCoffeeChoices():
    [setting] = GameConf.PresetRemoteSettings()
    assert (setting.key, setting.values, setting.default) == ("PresetModeCoffee", [80, 60], 80)
