from Fakes import (
    FAKE_ACCOUNTS_INI,
    FAKE_LANGUAGE_DEFAULT,
    FAKE_LANGUAGES,
    FAKE_LAUNCH_MODES,
    BuildGeneralPreview,
    BuildKeybindsPreview,
)

from automaton_gui import Game as game_conf
from automaton_gui.Inischema import FindSchema, LoadSchema, Update
from automaton_gui.screens.ConfCommon import (
    GeneralEditor,
    KeybindsEditor,
)
from automaton_gui.screens.ConfigEditor import IniEditor
from automaton_gui.screens.IniFile import IniRead
from automaton_gui.screens.SharedSettings import LOG_LEVELS
from zzz_automaton.gui import GameConf as zzz_game_conf
from zzz_automaton.utils.Key import Key, _KeyProperty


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
    assert not editor._controls["General.dx12_support"].isChecked()
    # the conf starts on "Ask every time"
    assert editor._controls["General.launchMode"].currentData() == game_conf.CONF.Default("General", "launchMode")


def test_ActiveAccountListsNamesFromAccountsFile(qapp, tmp_path):
    # Was a raw 0-9 spin box; now a dropdown of the same account names shown
    # in the launch window's own account selector (DisplayAccountName).
    accounts = tmp_path / "Accounts.ini"
    accounts.write_text(FAKE_ACCOUNTS_INI, encoding="utf-8")
    editor = _General(tmp_path / "g.conf", accountsFile=str(accounts))
    combo = editor._controls["General.activeAccount"]
    assert [combo.itemText(i) for i in range(combo.count())] == [
        "player.one@example.com",
        "alt.account@example.com",
    ]
    assert [combo.itemData(i) for i in range(combo.count())] == ["0", "2"]


def test_InjectedLanguagesPopulateDropdown(qapp, tmp_path):
    langs = ["Klingon", "Sindarin"]
    editor = _General(tmp_path / "g.conf", languages=langs, languageDefault="Klingon")
    combo = editor._controls["General.language"]
    assert [combo.itemText(i) for i in range(combo.count())] == langs
    assert combo.currentText() == "Klingon"


def test_GeneralRoundTripsToConf(qapp, tmp_path):
    accounts = tmp_path / "Accounts.ini"
    accounts.write_text(FAKE_ACCOUNTS_INI, encoding="utf-8")
    conf = tmp_path / "zzz.conf"
    editor = _General(conf, accountsFile=str(accounts))
    editor._controls["General.log_level"].setCurrentIndex(LOG_LEVELS.index("DEBUG"))
    editor._controls["General.activeAccount"].setCurrentIndex(1)  # Account2 -> "2"
    editor._controls["General.dx12_support"].setChecked(True)
    editor._controls["General.launchMode"].setCurrentIndex(0)  # value 1
    editor.Save()

    assert IniRead(conf, "General", "log_level") == "DEBUG"
    assert IniRead(conf, "General", "activeAccount") == "2"
    assert IniRead(conf, "General", "dx12_support") == "1"
    assert IniRead(conf, "General", "launchMode") == "1"


# ---- keybinds schema structure ----
def test_MuteHotkeyDefaultsToAltM(qapp, tmp_path):
    editor = KeybindsEditor(tmp_path / "k.conf")
    assert editor._controls["HotkeySettings.MuteGameHK"].value() == "~!m"


def test_KeybindsRoundTripsToConf(qapp, tmp_path):
    conf = tmp_path / "zzz.conf"
    editor = KeybindsEditor(conf)
    editor._controls["GameKeySettings.bag_key"].SetValue("v")
    editor._controls["HotkeySettings.AutoCombatHK"].SetValue("F10")
    editor._controls["HotkeySettings.Account3HK"].SetValue("~NumpadAdd")
    editor.Save()

    assert IniRead(conf, "GameKeySettings", "bag_key") == "v"
    assert IniRead(conf, "HotkeySettings", "AutoCombatHK") == "~F10"
    assert IniRead(conf, "HotkeySettings", "Account3HK") == "~NumpadAdd"


def test_EveryGameKeyTheAutomatonReadsHasADefaultAndAKeybindsRow(qapp, tmp_path):
    declared = [(prop._iniKey, prop._default) for prop in vars(Key).values() if isinstance(prop, _KeyProperty)]
    assert declared
    editor = KeybindsEditor(tmp_path / "k.conf")
    for confKey, default in declared:
        assert game_conf.CONF.Default("GameKeySettings", confKey) == default
        assert f"GameKeySettings.{confKey}" in editor._controls


def test_GeneralAndKeybindsWriteSameFile(qapp, tmp_path):
    accounts = tmp_path / "Accounts.ini"
    accounts.write_text(FAKE_ACCOUNTS_INI, encoding="utf-8")
    conf = tmp_path / "shared.conf"
    g = _General(conf, accountsFile=str(accounts))
    g._controls["General.activeAccount"].setCurrentIndex(1)  # Account2 -> "2"
    g.Save()
    k = KeybindsEditor(conf)
    k._controls["GameKeySettings.bag_key"].SetValue("n")
    k.Save()
    # both sections coexist in the one file
    assert IniRead(conf, "General", "activeAccount") == "2"
    assert IniRead(conf, "GameKeySettings", "bag_key") == "n"


# ---- preview hooks ----
def test_PreviewsBuild(qapp):
    assert isinstance(BuildGeneralPreview(), IniEditor)
    assert isinstance(BuildKeybindsPreview(), IniEditor)


def test_OldConfGetsThePresetHotkeyRenamedAndTheBattleHotkeyDropped(tmp_path):
    conf = tmp_path / "old.conf"
    conf.write_text(
        "[Meta]\nversion=4\n\n[HotkeySettings]\nPresetAutomaton=F10\nBattleHK=~Tab\nDailiesHK=F1\n",
        encoding="utf-8",
    )
    Update(game_conf.CONF, conf, "ZZZ-Automaton")
    assert IniRead(conf, "HotkeySettings", "PresetAutomatonHK") == "F10"
    assert IniRead(conf, "HotkeySettings", "PresetAutomaton", "") == ""
    assert IniRead(conf, "HotkeySettings", "BattleHK", "") == ""
    assert IniRead(conf, "HotkeySettings", "DailiesHK") == "F1"


def test_OldSavLosesTheUnusedBatteryKey(tmp_path):
    sav = tmp_path / "old.sav"
    sav.write_text("[Meta]\nversion=1\n\n[State]\nStageTypeID=3\nBattery=60\n", encoding="utf-8")
    Update(LoadSchema(FindSchema(zzz_game_conf.__file__)).FILES["sav"], sav, "ZZZ-Automaton")
    assert IniRead(sav, "State", "Battery", "") == ""
    assert IniRead(sav, "State", "StageTypeID") == "3"


def test_KeybindsOfferThePresetSuiteHotkeyAndNoBattleHotkey(qapp, tmp_path):
    editor = KeybindsEditor(tmp_path / "k.conf")
    assert "HotkeySettings.PresetAutomatonHK" in editor._controls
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
