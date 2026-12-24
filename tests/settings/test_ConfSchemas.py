import pytest

from automaton_gui.config.Inischema import FindSchema, LoadSchema, Update
from automaton_gui.preview.Fakes import FAKE_LANGUAGE_DEFAULT, FAKE_LANGUAGES, FAKE_LAUNCH_MODES
from automaton_gui.runtime import Game as game_conf
from automaton_gui.screens.settings.schema.ConfCommon import GeneralEditor, KeybindsEditor
from automaton_gui.screens.settings.schema.IniFile import IniRead
from zzz_automaton.gui import GameConf as zzz_game_conf
from zzz_automaton.types.LaunchOption import LaunchOption
from zzz_automaton.utils.hotkeys.Key import Key, _KeyProperty


def _General(file, **kw):
    # Runtime carries no fake data; the dev tests inject the AHK-derived dropdown
    # data the same way config_menu does from the real config payload.
    kw.setdefault("languages", FAKE_LANGUAGES)
    kw.setdefault("languageDefault", FAKE_LANGUAGE_DEFAULT)
    kw.setdefault("launchModes", FAKE_LAUNCH_MODES)
    return GeneralEditor(file, **kw)


# ---- general schema structure ----
def test_GeneralHasEverySetting(qapp, tmp_path):
    editor = _General(tmp_path / "g.conf")
    for name in (
        "General.game_exe",
        "General.xxmi_exe",
        "General.xxmi_enabled",
        "General.log_level",
        "General.language",
        "General.launchMode",
        "General.show_report",
        "General.overlay_enabled",
        "General.team_hover",
        "General.dx12_support",
        "General.activeAccount",
        "EventReminders.pre_combat_reminder",
    ):
        assert name in editor._controls


def test_GeneralDefaults(qapp, tmp_path):
    editor = _General(tmp_path / "g.conf")
    assert editor._controls["General.log_level"].currentText() == game_conf.CONF.Default("General", "log_level")
    assert editor._controls["General.activeAccount"].currentData() == "0"
    assert editor._controls["General.show_report"].isChecked()
    assert editor._controls["General.team_hover"].currentText() == "One bar per portrait"
    assert not editor._controls["General.dx12_support"].isChecked()
    # the conf starts on "Ask every time"
    assert editor._controls["General.launchMode"].currentData() == game_conf.CONF.Default("General", "launchMode")


def test_EveryGameKeyTheAutomatonReadsHasADefaultAndAKeybindsRow(qapp, tmp_path):
    declared = [(prop._iniKey, prop._default) for prop in vars(Key).values() if isinstance(prop, _KeyProperty)]
    assert declared
    editor = KeybindsEditor(tmp_path / "k.conf")
    for confKey, default in declared:
        assert game_conf.CONF.Default("GameKeySettings", confKey) == default
        assert f"GameKeySettings.{confKey}" in editor._controls


def test_OldConfGetsThePresetHotkeyRenamedAndTheBattleHotkeyDropped(tmp_path):
    conf = tmp_path / "old.conf"
    conf.write_text(
        "[Meta]\nversion=4\n\n[HotkeySettings]\nPresetAutomaton=F10\nBattleHK=~Tab\nDailiesHK=F1\n",
        encoding="utf-8",
    )
    Update(game_conf.CONF, conf, "ZZZ-Automaton")
    assert IniRead(conf, "HotkeySettings", "DoDailiesEnergyPresetHK") == "F10"
    assert IniRead(conf, "HotkeySettings", "PresetAutomaton", "") == ""
    assert IniRead(conf, "HotkeySettings", "BattleHK", "") == ""
    assert IniRead(conf, "HotkeySettings", "DoErrandsHK") == "F1"


def test_OldConfKeepsTheSuiteHotkeysUnderTheEntrypointNames(tmp_path):
    conf = tmp_path / "old.conf"
    conf.write_text(
        "[Meta]\nversion=8\n\n[HotkeySettings]\nDailiesHK=F1\nAutoCombatHK=F2\nBasicAutomatonHK=F3\n"
        "InteractiveAutomatonHK=F4\nPresetAutomatonHK=F6\n",
        encoding="utf-8",
    )
    Update(game_conf.CONF, conf, "ZZZ-Automaton")
    expected = {"DoErrandsHK": "F1", "FarmMatsHK": "F2", "DoDailiesHK": "F3",
                "DoDailiesEnergyHK": "F4", "DoDailiesEnergyPresetHK": "F6"}
    for key, value in expected.items():
        assert IniRead(conf, "HotkeySettings", key) == value
    for oldKey in ("DailiesHK", "AutoCombatHK", "BasicAutomatonHK", "InteractiveAutomatonHK", "PresetAutomatonHK"):
        assert IniRead(conf, "HotkeySettings", oldKey, "") == ""


def test_OldSavLosesTheUnusedBatteryKey(tmp_path):
    sav = tmp_path / "old.sav"
    sav.write_text("[Meta]\nversion=1\n\n[State]\nStageTypeID=3\nBattery=60\n", encoding="utf-8")
    Update(LoadSchema(FindSchema(zzz_game_conf.__file__)).FILES["sav"], sav, "ZZZ-Automaton")
    assert IniRead(sav, "State", "Battery", "") == ""
    assert IniRead(sav, "State", "StageTypeID") == "3"


def test_KeybindsOfferThePresetSuiteHotkeyAndNoBattleHotkey(qapp, tmp_path):
    editor = KeybindsEditor(tmp_path / "k.conf")
    assert "HotkeySettings.DoDailiesEnergyPresetHK" in editor._controls
    assert "HotkeySettings.BattleHK" not in editor._controls


def test_OldConfKeepsItsExePathsUnderTheExeKeys(tmp_path):
    conf = tmp_path / "old.conf"
    conf.write_text(
        "[Meta]\nversion=5\n\n[General]\ngame_path=path\\to\\ZenlessZoneZero.exe\n"
        "xxmi_path=path\\to\\XXMI Launcher.exe\n",
        encoding="utf-8",
    )
    Update(game_conf.CONF, conf, "ZZZ-Automaton")
    assert IniRead(conf, "General", "game_exe") == "path\\to\\ZenlessZoneZero.exe"
    assert IniRead(conf, "General", "xxmi_exe") == "path\\to\\XXMI Launcher.exe"
    assert IniRead(conf, "General", "game_path", "") == ""
    assert IniRead(conf, "General", "xxmi_path", "") == ""


@pytest.mark.parametrize("number, mode", [
    ("0", LaunchOption.LAUNCH_GUI),
    ("1", LaunchOption.LAUNCH),
    ("2", LaunchOption.LAUNCH_LOGIN),
    ("3", LaunchOption.DAILIES),
    ("4", LaunchOption.DAILIES_ENERGY),
    ("5", LaunchOption.OUTPOST),
    ("6", LaunchOption.HOLLOW_ZERO),
    ("7", LaunchOption.EVERYTHING),
])
def test_OldConfStoresTheLaunchModeByKey(tmp_path, number, mode):
    conf = tmp_path / "old.conf"
    conf.write_text(f"[Meta]\nversion=9\n\n[General]\nlaunchMode={number}\n", encoding="utf-8")
    Update(game_conf.CONF, conf, "ZZZ-Automaton")
    assert IniRead(conf, "General", "launchMode") == mode


def test_OldConfKeepsAnUnknownLaunchModeForTheMenuToCatch(tmp_path):
    conf = tmp_path / "old.conf"
    conf.write_text("[Meta]\nversion=9\n\n[General]\nlaunchMode=42\n", encoding="utf-8")
    Update(game_conf.CONF, conf, "ZZZ-Automaton")
    assert IniRead(conf, "General", "launchMode") == "42"


def test_NewConfOpensTheLaunchMenu(tmp_path):
    conf = tmp_path / "new.conf"
    Update(game_conf.CONF, conf, "ZZZ-Automaton")
    assert IniRead(conf, "General", "launchMode") == LaunchOption.LAUNCH_GUI


def test_ConfFromBeforeHollowZeroKeepsDoEverything(tmp_path):
    conf = tmp_path / "old.conf"
    conf.write_text("[Meta]\nversion=0\n\n[General]\nlaunchMode=6\n", encoding="utf-8")
    Update(game_conf.CONF, conf, "ZZZ-Automaton")
    assert IniRead(conf, "General", "launchMode") == LaunchOption.EVERYTHING
