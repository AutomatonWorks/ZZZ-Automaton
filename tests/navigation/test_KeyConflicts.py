from __future__ import annotations

from automaton_gui.screens.settings.schema.ConfCommon import KeybindsEditor


def test_ZzzGeneralBattleAndQolKeysMayShareKeys(qapp, tmp_path):
    editor = KeybindsEditor(tmp_path / "ZZZ-Automaton.conf")
    # Characters and Switch Character - Previous are both C by default
    assert editor._HotkeyConflict("GameKeySettings.switch_previous_key", "c") == ""
    # QoL Next and Special attack are both E
    assert editor._HotkeyConflict("QoLKeys.qol_next", "e") == ""
    assert editor._HotkeyConflict("GameKeySettings.bag_key", "c") != ""
    assert editor._HotkeyConflict("HotkeySettings.DoErrandsHK", "c") != ""
