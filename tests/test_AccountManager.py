from Fakes import FAKE_STAGES, FAKE_TYPES, BuildAccountManagerPreview
import pytest

from automaton_gui.Game import (
    ACCOUNT_NAME_KEY,
    OUTPOST_ACTION_KEY,
    OUTPOST_LOCK_KEY,
    OUTPOST_MAX_KEY,
    PRESET_SKIP_KEY,
    PRESET_STAGE_KEY,
    PRESET_TYPE_KEY,
)
from automaton_gui.screens.AccountManager import (
    ACCOUNTS_TITLE,
    MAX_ACCOUNTS,
    AccountManagerEditor,
    AccountManagerGUI,
)
from automaton_gui.screens.AccountsFile import DisplayAccountName, ExistingAccounts
from automaton_gui.screens.IniFile import DeleteSection, IniApply, IniRead


def _AccountsFile(tmp_path, sections):
    """Write an accounts ini with {section: {key: val}} and return its path."""
    f = tmp_path / "Accounts.ini"
    updates = {}
    for section, keys in sections.items():
        for key, val in keys.items():
            updates[(section, key)] = val
    IniApply(f, updates)
    return f


# ---- account detection -------------------------------------------------------
def test_Account0AlwaysPresentOnEmptyFile(qapp, tmp_path):
    editor = AccountManagerEditor(tmp_path / "missing.ini")
    assert editor._AccountSections() == ["Account0"]
    assert "Account0.coffee" in editor._controls


def test_ExistingAccountsDetectedAndAccount0Inserted(qapp, tmp_path):
    f = _AccountsFile(tmp_path, {"Account2": {"mail": "two@x.com"}})
    assert ExistingAccounts(f) == ["Account2"]
    editor = AccountManagerEditor(f)
    # Account0 (no mail) is prepended so one account always exists
    assert editor._AccountSections() == ["Account0", "Account2"]


def test_AccountOrderIsNumeric(qapp, tmp_path):
    f = _AccountsFile(
        tmp_path,
        {"Account0": {"mail": "a"}, "Account3": {"mail": "d"}, "Account1": {"mail": "b"}},
    )
    assert ExistingAccounts(f) == ["Account0", "Account1", "Account3"]


# ---- account dropdown ----------------------------------------------------------
def _Pick(editor, section):
    combo = editor._accountCombo
    combo.setCurrentIndex(combo.findData(section))


def _AccountsInDropdown(editor):
    combo = editor._accountCombo
    return [combo.itemData(i) for i in range(combo.count())]


# ---- field load --------------------------------------------------------------
def test_FieldsLoadFromIni(qapp, tmp_path):
    f = _AccountsFile(
        tmp_path,
        {
            "Account0": {
                "mail": "p@x.com",
                "coffee": "60",
                "use_battery_backup": "1",
                "promoter_column": "4",
                "end_screen": "2",
            }
        },
    )
    editor = AccountManagerEditor(f)
    assert editor._controls["Account0.coffee"].currentData() == 60
    assert editor._controls["Account0.use_battery_backup"].isChecked()
    assert editor._controls["Account0.promoter_column"].value() == 4
    assert editor._controls["Account0.end_screen"].currentData() == 2
    # header shows the mail
    assert editor.ValueOf("Account0.coffee") == 60


# ---- save (surgical, all accounts) -------------------------------------------
def test_SaveRoundTripsChangedField(qapp, tmp_path):
    f = _AccountsFile(tmp_path, {"Account0": {"mail": "p@x.com", "coffee": "80"}})
    editor = AccountManagerEditor(f)
    editor._controls["Account0.coffee"].setCurrentIndex(1)  # 60
    editor._controls["Account0.promoter_column"].setValue(5)
    editor._controls[f"Account0.{ACCOUNT_NAME_KEY}"].setText("Belle")
    editor._controls[f"Account0.{PRESET_SKIP_KEY}"].setChecked(True)
    editor.Save()
    assert IniRead(f, "Account0", "coffee") == "60"
    assert IniRead(f, "Account0", "promoter_column") == "5"
    assert IniRead(f, "Account0", ACCOUNT_NAME_KEY) == "Belle"
    assert IniRead(f, "Account0", PRESET_SKIP_KEY) == "1"


def test_SavePreservesNonSchemaKeys(qapp, tmp_path):
    f = _AccountsFile(
        tmp_path,
        {
            "Account0": {"mail": "p@x.com", "passwd": "hunter2", "coffee": "80"},
            "Account2": {"mail": "two@x.com", "passwd": "sekret"},
        },
    )
    editor = AccountManagerEditor(f)
    editor._controls["Account0.coffee"].setCurrentIndex(1)  # 60
    editor.Save()
    # schema field changed, login keys for both accounts untouched
    assert IniRead(f, "Account0", "coffee") == "60"
    assert IniRead(f, "Account0", "passwd") == "hunter2"
    assert IniRead(f, "Account0", "mail") == "p@x.com"
    assert IniRead(f, "Account2", "mail") == "two@x.com"
    assert IniRead(f, "Account2", "passwd") == "sekret"


def test_SaveFiresOnSaveCallback(qapp, tmp_path):
    seen = []
    editor = AccountManagerEditor(
        tmp_path / "Accounts.ini", onSave=lambda: seen.append(True)
    )
    editor.Save()
    assert seen == [True]


def test_EnterSaves(qapp, tmp_path):
    f = _AccountsFile(tmp_path, {"Account0": {"mail": "p@x.com", "coffee": "80"}})
    editor = AccountManagerEditor(f)
    editor._controls["Account0.coffee"].setCurrentIndex(1)  # 60
    editor.OnEnter()
    assert IniRead(f, "Account0", "coffee") == "60"


# ---- dirty / close -----------------------------------------------------------
def test_CloseVetoesWhenDirtyAndDiscardDeclined(qapp, tmp_path):
    f = _AccountsFile(tmp_path, {"Account0": {"mail": "p@x.com", "coffee": "80"}})
    editor = AccountManagerEditor(f)
    editor._ConfirmDiscard = lambda: False
    editor._controls["Account0.coffee"].setCurrentIndex(1)
    assert editor.OnClose() is True  # vetoed
    editor._ConfirmDiscard = lambda: True
    assert editor.OnClose() is False  # discarded


# ---- add / remove ------------------------------------------------------------
@pytest.mark.parametrize(
    "mails, expected",
    [(["Account0", "Account1"], 2), (["Account0", "Account3"], 4)],
)


def test_NextAccountIdFollowsTheHighest(qapp, tmp_path, mails, expected):
    f = _AccountsFile(tmp_path, {section: {"mail": "a"} for section in mails})
    editor = AccountManagerEditor(f)
    assert editor._NextAccountId() == expected


def test_RemovedAccountIdIsNeverReused(qapp, tmp_path):
    f = _AccountsFile(
        tmp_path, {"Account0": {"mail": "a"}, "Account1": {"mail": "b"}, "Account2": {"mail": "c"}}
    )
    editor = AccountManagerEditor(f)
    editor._ConfirmRemove = lambda section: True
    for section in ("Account2", "Account1"):
        _Pick(editor, section)
        editor._Remove()
    assert editor._NextAccountId() == 3


def test_AddButtonFollowsTheFreeSlots(qapp, tmp_path):
    editor = AccountManagerEditor(tmp_path / "Accounts.ini")
    assert editor._addBtn.isEnabled()
    full = {f"Account{i}": {"mail": f"m{i}@x.com"} for i in range(MAX_ACCOUNTS)}
    editor = AccountManagerEditor(_AccountsFile(tmp_path, full))
    assert not editor._addBtn.isEnabled()
    assert editor._NextAccountId() is None


# ---- DeleteSection helper ---------------------------------------------------
def test_DeleteSectionSurgical(qapp, tmp_path):
    f = _AccountsFile(
        tmp_path,
        {
            "Account0": {"mail": "a", "coffee": "80"},
            "Account1": {"mail": "b", "coffee": "60"},
            "Account2": {"mail": "c"},
        },
    )
    DeleteSection(f, "Account1")
    assert IniRead(f, "Account1", "mail", "GONE") == "GONE"
    assert IniRead(f, "Account0", "mail") == "a"
    assert IniRead(f, "Account2", "mail") == "c"


def test_DeleteSectionMissingFileIsNoop(qapp, tmp_path):
    DeleteSection(tmp_path / "nope.ini", "Account1")  # must not raise


# ---- preview -----------------------------------------------------------------
def test_PreviewBuilds(qapp):
    win = BuildAccountManagerPreview()
    assert isinstance(win, AccountManagerGUI)
    assert win.title == ACCOUNTS_TITLE
    # the fake file has Account0 + Account2; Account0 is shown
    assert win._accountCombo.currentData() == "Account0"
    assert "Account2" in _AccountsInDropdown(win)


# ---- grouped layout ------------------------------------------------------------
def _GroupTitles(body):
    from PySide6.QtWidgets import QLabel
    return [w.text() for w in body.findChildren(QLabel) if w.font().bold()]


def test_TeamSlotsAndMindscapesLeftTheAccountForm(qapp, tmp_path):
    editor = AccountManagerEditor(tmp_path / "Accounts.ini")
    for key in ("MiyabiTeam", "YsgTeam", "YsgTeam2", "RemielleTeam", "Miyabi", "YeShunguang", "Remielle"):
        assert f"Account0.{key}" not in editor._controls


# ---- preset stage picker button (reuses StageSelectGUI directly) --------------
def test_PresetStageButtonFollowsTheSelectedAccount(qapp, tmp_path):
    f = _AccountsFile(tmp_path, {"Account0": {"mail": "a"}, "Account1": {"mail": "b"}})
    editor = AccountManagerEditor(f, stageTypes=FAKE_TYPES, stageStages=FAKE_STAGES)
    assert list(editor._presetButtons) == ["Account0"]
    _Pick(editor, "Account1")
    assert list(editor._presetButtons) == ["Account1"]


def test_PresetStageButtonShowsTheSavedStage(qapp, tmp_path):
    savedType = FAKE_TYPES[1].id
    savedStage = FAKE_STAGES[savedType][1]
    f = _AccountsFile(tmp_path, {
        "Account0": {"mail": "a", PRESET_TYPE_KEY: str(savedType), PRESET_STAGE_KEY: str(savedStage.id)},
    })
    editor = AccountManagerEditor(
        f, stageTypes=FAKE_TYPES, stageStages=FAKE_STAGES
    )
    assert editor._presetButtons["Account0"].toolTip() == savedStage.name


def test_PresetStageButtonShowsNotSetWhenUnconfigured(qapp, tmp_path):
    editor = AccountManagerEditor(
        tmp_path / "Accounts.ini", stageTypes=FAKE_TYPES, stageStages=FAKE_STAGES,
    )
    assert "not set" in editor._presetButtons["Account0"].text()


def test_PresetStagePickerWritesImmediatelyAndDoesNotLeakBetweenAccounts(qapp, tmp_path):
    f = _AccountsFile(tmp_path, {"Account0": {"mail": "a"}, "Account1": {"mail": "b"}})
    editor = AccountManagerEditor(
        f, stageTypes=FAKE_TYPES, stageStages=FAKE_STAGES
    )
    editor._OpenPresetStagePicker("Account0")
    picker = editor._childEditors[-1]
    pickedType = FAKE_TYPES[1].id
    pickedStage = FAKE_STAGES[pickedType][0]
    picker._SelectTypeById(pickedType)
    picker._SelectStageById(pickedStage.id)
    picker._Confirm()

    assert IniRead(f, "Account0", PRESET_TYPE_KEY) == str(pickedType)
    assert IniRead(f, "Account0", PRESET_STAGE_KEY) == str(pickedStage.id)
    assert editor._presetButtons["Account0"].toolTip() == pickedStage.name
    assert IniRead(f, "Account1", PRESET_TYPE_KEY, "0") == "0"


def test_PresetStagePickerIsSelectStagePickOnly(qapp, tmp_path):
    f = tmp_path / "Accounts.ini"
    editor = AccountManagerEditor(f, stageTypes=FAKE_TYPES, stageStages=FAKE_STAGES)
    editor._OpenPresetStagePicker("Account0")
    picker = editor._childEditors[-1]
    try:
        assert picker._start.text() == "Select stage"
        assert picker._presetNote.isHidden()
    finally:
        picker.close()


# ---- save round-trips the remaining fields -------------------------------------
# ---- header display name --------------------------------------------------------
def test_DisplayNameFallsBackMailThenSection(qapp, tmp_path):
    f = _AccountsFile(tmp_path, {
        "Account0": {"mail": "a@x.com", ACCOUNT_NAME_KEY: "Belle"},
        "Account1": {"mail": "b@x.com"},
    })
    assert DisplayAccountName(f, "Account0") == "Belle"
    assert DisplayAccountName(f, "Account1") == "b@x.com"
    assert DisplayAccountName(f, "Account2") == "Account2"


# ---- outpost commissions ----------------------------------------------------------
def test_OutpostLockDisablesRunsAndAction(qapp, tmp_path):
    editor = AccountManagerEditor(tmp_path / "Accounts.ini")
    editor._controls[f"Account0.{OUTPOST_LOCK_KEY}"].setChecked(True)
    assert not editor._controls[f"Account0.{OUTPOST_MAX_KEY}"].isEnabled()
    assert not editor._controls[f"Account0.{OUTPOST_ACTION_KEY}"].isEnabled()
    editor._controls[f"Account0.{OUTPOST_LOCK_KEY}"].setChecked(False)
    assert editor._controls[f"Account0.{OUTPOST_MAX_KEY}"].isEnabled()


def test_EveryAccountSettingHasAShortTooltip(qapp, tmp_path):
    editor = AccountManagerEditor(tmp_path / "Accounts.ini")
    for name, setting in editor.settings.items():
        assert setting.help, name
        assert len(setting.help) <= 50, name
        assert editor._controls[name].toolTip() == setting.help


def test_TrainingTargetRowGrowsWithTheRoster(qapp, tmp_path):
    editor = AccountManagerEditor(tmp_path / "Accounts.ini")
    row = editor._controls["Account0.trainingTarget_row"]
    row.setValue(25)
    assert row.value() == 25


def test_LoginFieldsAreInTheForm(qapp, tmp_path):
    from PySide6.QtWidgets import QLineEdit
    editor = AccountManagerEditor(tmp_path / "Accounts.ini")
    assert "Account0.mail" in editor._controls
    assert editor._controls["Account0.passwd"].echoMode() == QLineEdit.EchoMode.Password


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
