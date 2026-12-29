from automaton_gui.runtime.Game import OUTPOST_ACTION_KEY, OUTPOST_LOCK_KEY, OUTPOST_MAX_KEY
from automaton_gui.screens.accounts.AccountManager import AccountManagerEditor
from automaton_gui.screens.settings.schema.IniFile import IniApply, IniRead


def test_TeamSlotsAndMindscapesLeftTheAccountForm(qapp, tmp_path):
    editor = AccountManagerEditor(tmp_path / "Accounts.ini")
    for key in ("MiyabiTeam", "YsgTeam", "YsgTeam2", "RemielleTeam", "Miyabi", "YeShunguang", "Remielle"):
        assert f"Account0.{key}" not in editor._controls


def test_TheUidIsSavedInItsOwnAccount(qapp, tmp_path):
    file = tmp_path / "Accounts.ini"
    IniApply(file, {("Account0", "mail"): "a@example.com", ("Account1", "mail"): "b@example.com"})
    editor = AccountManagerEditor(file)
    editor._controls["Account0.uid"].setText("1234567890")
    editor.Save()
    assert IniRead(file, "Account0", "uid", "") == "1234567890"
    assert IniRead(file, "Account1", "uid", "") == ""


# ---- outpost commissions ----------------------------------------------------------
def test_OutpostLockDisablesRunsAndAction(qapp, tmp_path):
    editor = AccountManagerEditor(tmp_path / "Accounts.ini")
    editor._controls[f"Account0.{OUTPOST_LOCK_KEY}"].setChecked(True)
    assert not editor._controls[f"Account0.{OUTPOST_MAX_KEY}"].isEnabled()
    assert not editor._controls[f"Account0.{OUTPOST_ACTION_KEY}"].isEnabled()
    editor._controls[f"Account0.{OUTPOST_LOCK_KEY}"].setChecked(False)
    assert editor._controls[f"Account0.{OUTPOST_MAX_KEY}"].isEnabled()


def test_TurnedOffCommissionsLeaveTheEndActionToTheLock(qapp, tmp_path):
    controls = AccountManagerEditor(tmp_path / "Accounts.ini")._controls
    controls["Account0.OutpostsEnabled"].setChecked(False)
    assert not controls[f"Account0.{OUTPOST_MAX_KEY}"].isEnabled()
    assert controls[f"Account0.{OUTPOST_ACTION_KEY}"].isEnabled()
    controls[f"Account0.{OUTPOST_LOCK_KEY}"].setChecked(True)
    assert not controls[f"Account0.{OUTPOST_ACTION_KEY}"].isEnabled()
    controls["Account0.OutpostsEnabled"].setChecked(True)
    assert not controls[f"Account0.{OUTPOST_MAX_KEY}"].isEnabled()


def test_EveryAccountSettingHasAShortTooltip(qapp, tmp_path):
    editor = AccountManagerEditor(tmp_path / "Accounts.ini")
    for name, setting in editor.settings.items():
        assert setting.help, name
        assert len(setting.help) <= 50, name
        assert editor._controls[name].toolTip() == setting.help


def test_TrainingTargetColumnStopsAtSixButRowHasNoCap(qapp, tmp_path):
    editor = AccountManagerEditor(tmp_path / "Accounts.ini")
    column = editor._controls["Account0.trainingTarget_column"]
    row = editor._controls["Account0.trainingTarget_row"]
    column.setValue(25)
    row.setValue(25)
    assert column.value() == 6
    assert row.value() == 25


def test_AutoTempleOnlyShowsForWaifei(qapp, tmp_path):
    areas = [(1, "Sixth Street"), (2, "Waifei")]
    editor = AccountManagerEditor(tmp_path / "Accounts.ini", dailiesAreas=areas, dailiesDefault=2)
    temple = editor._controls["Account0.auto_temple"]
    area = editor._controls["Account0.DailiesArea"]
    area.setCurrentIndex(area.findData(2))
    assert not temple.isHidden()
    area.setCurrentIndex(area.findData(1))
    assert temple.isHidden()


def test_WaifeiAreaMatchesTheRuntimeId():
    from zzz_automaton.gui.GameConf import WAIFEI_AREA
    from zzz_automaton.types.DailiesArea import DailiesArea
    assert WAIFEI_AREA == DailiesArea.WAIFEI
