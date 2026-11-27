from __future__ import annotations

import pytest

from automaton_gui.screens.ConfCommon import KeybindsEditor
from automaton_gui.screens.ConfigEditor import IniEditor
from automaton_gui.screens.SettingsSchema import GameKeySetting, HotkeySetting, SettingSection


def _Editor(tmp_path) -> IniEditor:
    schema = [SettingSection(
        "Keys",
        GameKeySetting("open", "Open", default="c", conflictGroup="menu"),
        GameKeySetting("menu2", "Other menu", default="j", conflictGroup="menu"),
        GameKeySetting("dodge", "Dodge", default="x", conflictGroup="battle"),
        HotkeySetting("macro", "Macro", default="F5"),
    )]
    return IniEditor(tmp_path / "keys.conf", schema)


@pytest.mark.parametrize(("setting", "value", "clashesWith"), [
    ("Keys.dodge", "c", ""),
    ("Keys.menu2", "c", "Open"),
    ("Keys.macro", "x", "Dodge"),
    ("Keys.dodge", "F5", "Macro"),
], ids=["other-group-may-match", "same-group-clashes", "hotkey-vs-key", "key-vs-hotkey"])
def test_HotkeyConflictFollowsTheConflictGroups(qapp, tmp_path, setting, value, clashesWith):
    assert _Editor(tmp_path)._HotkeyConflict(setting, value) == clashesWith


def test_ZzzGeneralBattleAndQolKeysMayShareKeys(qapp, tmp_path):
    editor = KeybindsEditor(tmp_path / "ZZZ-Automaton.conf")
    # Characters and Switch Character - Previous are both C by default
    assert editor._HotkeyConflict("GameKeySettings.switch_previous_key", "c") == ""
    # QoL Next and Special attack are both E
    assert editor._HotkeyConflict("QoLKeys.qol_next", "e") == ""
    assert editor._HotkeyConflict("GameKeySettings.bag_key", "c") != ""
    assert editor._HotkeyConflict("HotkeySettings.DailiesHK", "c") != ""
