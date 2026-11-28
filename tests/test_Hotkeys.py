import sys

import pytest
from PySide6.QtCore import QEvent, Qt
from PySide6.QtGui import QKeyEvent
from PySide6.QtWidgets import QApplication

from automaton_gui.framework import Hotkeys, KeyNames
from automaton_gui.framework.HotkeyField import HotkeyField
from automaton_gui.screens.ConfigEditor import IniEditor
from automaton_gui.screens.SettingsSchema import GameKeySetting, HotkeySetting, SettingSection

# Key names and punctuation come from the Windows keyboard layout and Qt's Windows translations.
windowsLayout = pytest.mark.skipif(sys.platform != "win32", reason="reads the Windows keyboard layout")

VK_SHIFT, VK_CTRL, VK_ALT = 0x10, 0x11, 0x12
VK_K, VK_F5, VK_F6, VK_TAB, VK_1, VK_ESC = 0x4B, 0x74, 0x75, 0x09, 0x31, 0x1B
VK_PGDN, VK_NUMPAD3, VK_OEM_1 = 0x22, 0x63, 0xBA
EXTENDED = 0xE000


def _Press(widget, vk, extended=False, release=False, autoRepeat=False):
    kind = QEvent.Type.KeyRelease if release else QEvent.Type.KeyPress
    scan = 0x40 | (EXTENDED if extended else 0)
    event = QKeyEvent(kind, 0, Qt.KeyboardModifier.NoModifier, scan, vk, 0, "", autoRepeat, 1)
    QApplication.sendEvent(widget, event)


def _Tap(widget, *keys):
    for vk in keys:
        _Press(widget, vk)
    for vk in reversed(keys):
        _Press(widget, vk, release=True)


@pytest.mark.parametrize(
    "value",
    ["~Tab & 1", "~NumpadIns", "~Alt & F8", "F5", "Home", "^+K", "~XButton1", "Shift", "vkBA", "^!#+Delete", "~Numpad9"],
)


def test_KnownValuesRoundTrip(value):
    parsed = Hotkeys.Parse(value)
    assert parsed is not None
    assert parsed.WithPrefix(Hotkeys.PrefixOf(value)).ToAhk().lower() == value.replace("^!#+", "^!+#").lower()


@pytest.mark.parametrize("value", ["", "Shift Up", "<^k", "nonsense", "Win"])
def test_UnsupportedValuesDoNotParse(value):
    assert Hotkeys.Parse(value) is None


def test_IdentityIgnoresPrefixAndModifierOrder():
    assert Hotkeys.Parse("~^+k").Identity() == Hotkeys.Parse("+^K").Identity()
    assert Hotkeys.Parse("^k").Identity() != Hotkeys.Parse("^+k").Identity()
    assert Hotkeys.Parse("~Tab & 1").Identity() == Hotkeys.Parse("Tab & 1").Identity()


def test_DisplayUsesNamesNotSymbols():
    assert Hotkeys.Parse("^+K").Display() == "Ctrl + Shift + K"
    assert Hotkeys.Parse("~XButton1").Display() == "Mouse 4"
    assert Hotkeys.Parse("!F5").Display() == "Alt + F5"


@pytest.mark.parametrize(
    "vk, extended, name",
    [
        (VK_PGDN, True, "PgDn"),
        (VK_PGDN, False, "NumpadPgDn"),
        (VK_NUMPAD3, False, "Numpad3"),
        (0x0D, True, "NumpadEnter"),
        (0x0D, False, "Enter"),
        (0x6F, True, "NumpadDiv"),
        (VK_F5, False, "F5"),
        (VK_K, False, "K"),
        (VK_OEM_1, False, "vkBA"),
        (0xAF, True, "Volume_Up"),
        (0xB3, True, "Media_Play_Pause"),
    ],
)


def test_NativeKeysMapToAhkNames(vk, extended, name):
    assert Hotkeys.AhkKeyFromNative(vk, extended) == name


def test_UnmappableNativeKeysAreIgnored():
    assert Hotkeys.AhkKeyFromNative(0xFF, False) is None


def _Capture(*steps):
    capture = Hotkeys.Capture()
    result = None
    for action, token, vk in steps:
        if action == "down":
            capture.Press(token, vk)
        elif action == "mouse":
            capture.PressMouse(token, vk)
        else:
            result = capture.Release(token)
    return result


def test_CaptureSingleKey():
    result = _Capture(("down", "a", VK_F5), ("up", "a", 0))
    assert result.ToAhk() == "F5"


def test_CaptureWaitsForTheLastRelease():
    capture = Hotkeys.Capture()
    capture.Press("ctrl", VK_CTRL)
    capture.Press("shift", VK_SHIFT)
    capture.Press("k", VK_K)
    assert capture.Release("k") is None
    assert capture.Release("shift") is None
    assert capture.Release("ctrl").ToAhk() == "^+K"


def test_CaptureTwoPlainKeysBecomeACustomCombination():
    result = _Capture(("down", "tab", VK_TAB), ("down", "one", VK_1), ("up", "one", 0), ("up", "tab", 0))
    assert result.ToAhk() == "Tab & 1"


def test_CaptureLoneModifierIsGeneric():
    assert _Capture(("down", "s", VK_SHIFT), ("up", "s", 0)).ToAhk() == "Shift"


def test_CaptureTwoLoneModifiersIsInvalid():
    result = _Capture(("down", "s", VK_SHIFT), ("down", "c", VK_CTRL), ("up", "s", 0), ("up", "c", 0))
    assert result is None


def test_CaptureModifierWithTwoKeysIsInvalid():
    steps = [("down", "c", VK_CTRL), ("down", "a", VK_TAB), ("down", "b", VK_1), ("up", "b", 0), ("up", "a", 0), ("up", "c", 0)]
    assert _Capture(*steps) is None


def test_CaptureMouseButtonWithModifier():
    result = _Capture(("down", "c", VK_CTRL), ("mouse", "m4", 4), ("up", "m4", 0), ("up", "c", 0))
    assert result.ToAhk() == "^XButton1"


def test_CaptureIgnoresUnmappableKeys():
    assert _Capture(("down", "x", 0xFF), ("up", "x", 0)) is None


def test_CaptureIgnoresUnknownRelease():
    capture = Hotkeys.Capture()
    assert capture.Release("never-pressed") is None
    assert not capture.active


def _Field(qapp, default="~F5", conflicts=None):
    field = HotkeyField(None, default)
    field.SetValue(default)
    field.SetConflictChecker(lambda value: (conflicts or {}).get(value, ""))
    field.edit.StartListening()
    return field


def test_FieldCapturesACombination(qapp):
    field = _Field(qapp)
    seen = []
    field.valueChanged.connect(seen.append)
    _Tap(field.edit, VK_CTRL, VK_K)
    assert field.value() == "~^K"
    assert seen == ["~^K"]
    assert not field.edit.listening
    assert field.edit.text() == "Ctrl + K"


@pytest.mark.parametrize(
    "value, expected",
    [("F5", "~F5"), ("~F5", "~F5"), ("$F5", "~$F5"), ("*^k", "~*^k"), ("Tab & 1", "~Tab & 1"), ("", ""), (" F6 ", "~F6")],
)


def test_PassthroughIsAlwaysForced(value, expected):
    assert Hotkeys.EnsurePassthrough(value) == expected


def test_FieldForcesPassthroughOnCaptureEvenWhenDefaultHasNone(qapp):
    field = _Field(qapp, default="Home")
    field.SetValue("")
    _Tap(field.edit, VK_F5)
    assert field.value() == "~F5"


def test_FieldForcesPassthroughOnLoadedValuesAndDefaults(qapp):
    field = _Field(qapp, default="Home")
    assert field.value() == "~Home"
    field.SetValue("F6")
    assert field.value() == "~F6"
    field.SetValue("~Home")
    assert not field.resetButton.isEnabled()


def test_EscapeCancelsAndKeepsTheOldValue(qapp):
    field = _Field(qapp)
    _Press(field.edit, VK_ESC)
    assert field.value() == "~F5"
    assert not field.edit.listening
    assert field.edit.text() == "F5"


def test_BackspaceAndDeleteAreOrdinaryKeys(qapp):
    field = _Field(qapp)
    _Tap(field.edit, 0x08)
    assert field.value() == "~Backspace"
    field.edit.StartListening()
    _Press(field.edit, 0x2E, extended=True)
    _Press(field.edit, 0x2E, extended=True, release=True)
    assert field.value() == "~Delete"


def test_AutoRepeatIsIgnored(qapp):
    field = _Field(qapp)
    _Press(field.edit, VK_F6)
    _Press(field.edit, VK_F6, autoRepeat=True)
    _Press(field.edit, VK_F6, release=True)
    assert field.value() == "~F6"


def test_DuplicateIsRefusedAndListeningContinues(qapp):
    field = _Field(qapp, conflicts={"~F6": "Battle"})
    _Tap(field.edit, VK_F6)
    assert field.value() == "~F5"
    assert field.edit.listening
    assert not field.warning.isHidden()
    assert "Battle" in field.warning.text()
    _Tap(field.edit, VK_K)
    assert field.value() == "~K"
    assert field.warning.isHidden()


def test_UnsupportedCombinationWarnsAndKeepsListening(qapp):
    field = _Field(qapp)
    _Tap(field.edit, VK_SHIFT, VK_CTRL)
    assert field.edit.listening
    assert not field.warning.isHidden()
    assert field.value() == "~F5"


@pytest.mark.parametrize(
    "vk, extended",
    [(VK_ALT, False), (VK_SHIFT, False), (VK_CTRL, False), (0x5B, True), (VK_ALT, True), (VK_CTRL, True), (0x5C, True)],
)


def test_LoneModifierIsRefusedWithItsOwnWarning(qapp, vk, extended):
    field = _Field(qapp)
    seen = []
    field.valueChanged.connect(seen.append)
    _Press(field.edit, vk, extended)
    _Press(field.edit, vk, extended, release=True)
    assert field.edit.listening
    assert field.value() == "~F5"
    assert seen == []
    assert "another key" in field.warning.text()


def test_AltgrAloneIsRefused(qapp):
    field = _Field(qapp)
    _Press(field.edit, VK_CTRL)
    _Press(field.edit, VK_ALT, extended=True)
    _Press(field.edit, VK_ALT, extended=True, release=True)
    _Press(field.edit, VK_CTRL, release=True)
    assert field.edit.listening
    assert field.value() == "~F5"
    assert not field.warning.isHidden()


def test_ModifierStillWorksInsideACombination(qapp):
    field = _Field(qapp)
    _Tap(field.edit, VK_ALT, VK_K)
    assert field.value() == "~!K"


def test_ClearAndResetButtons(qapp):
    field = _Field(qapp, default="~F5")
    field.SetValue("~F6")
    assert field.resetButton.isEnabled()
    field.clearButton.click()
    assert field.value() == ""
    assert not field.clearButton.isEnabled()
    field.resetButton.click()
    assert field.value() == "~F5"
    assert not field.resetButton.isEnabled()


def test_ResetIsRefusedWhenTheDefaultCollides(qapp):
    field = _Field(qapp, default="~F5", conflicts={"~F5": "Battle"})
    field.SetValue("~F6")
    field.resetButton.click()
    assert field.value() == "~F6"
    assert "Battle" in field.warning.text()


def test_TabIsCapturableWhileListening(qapp):
    field = _Field(qapp)
    assert field.edit.focusNextPrevChild(True) is False
    field.edit.StopListening()


def _Editor(tmp_path):
    return IniEditor(
        tmp_path / "test.conf",
        [
            SettingSection(
                "HotkeySettings",
                HotkeySetting("First", "First", default="~F5"),
                HotkeySetting("Second", "Second", default="~F6"),
            )
        ],
    )


def test_EditorLoadsDefaultsAndSavesCaptures(qapp, tmp_path):
    editor = _Editor(tmp_path)
    assert editor.ValueOf("HotkeySettings.First") == "~F5"
    field = editor._controls["HotkeySettings.First"]
    field.edit.StartListening()
    _Tap(field.edit, VK_K)
    assert editor.IsDirty()
    assert editor.Save()
    assert "First=~K" in (tmp_path / "test.conf").read_text(encoding="utf-8")


def test_EditorRefusesDuplicatesAcrossFields(qapp, tmp_path):
    editor = _Editor(tmp_path)
    field = editor._controls["HotkeySettings.First"]
    field.edit.StartListening()
    _Tap(field.edit, VK_F6)
    assert editor.ValueOf("HotkeySettings.First") == "~F5"
    assert "Second" in field.warning.text()


def test_EditorDuplicateCheckIgnoresPrefixAndModifierOrder(qapp, tmp_path):
    editor = _Editor(tmp_path)
    editor._controls["HotkeySettings.Second"].SetValue("^+K")
    field = editor._controls["HotkeySettings.First"]
    field.edit.StartListening()
    _Tap(field.edit, VK_SHIFT, VK_CTRL, VK_K)
    assert editor.ValueOf("HotkeySettings.First") == "~F5"


@windowsLayout
@pytest.mark.parametrize(
    "hotkey, allowModifiers, expected",
    [
        (Hotkeys.Hotkey("F1"), False, "F1"),
        (Hotkeys.Hotkey("C"), False, "c"),
        (Hotkeys.Hotkey("7"), False, "7"),
        (Hotkeys.Hotkey("Tab"), False, "Tab"),
        (Hotkeys.Hotkey("PgDn"), False, "PgDn"),
        (Hotkeys.Hotkey("LWin"), False, "LWin"),
        (Hotkeys.Hotkey("vkBD"), False, "vkBD"),
        (Hotkeys.Hotkey("vkdc"), False, "vkDC"),
        (Hotkeys.Hotkey("vkDE", "+"), True, "+vkDE"),
        (Hotkeys.Hotkey("vk41"), False, None),
        (Hotkeys.Hotkey("F6", "^"), True, "^F6"),
        (Hotkeys.Hotkey("F6", "^!"), True, "^!F6"),
        (Hotkeys.Hotkey("F6", "^"), False, None),
        (Hotkeys.Hotkey("F6", "#"), True, None),
        (Hotkeys.Hotkey("Numpad3"), False, None),
        (Hotkeys.Hotkey("NumpadPgDn"), False, None),
        (Hotkeys.Hotkey("XButton1"), False, None),
        (Hotkeys.Hotkey("Volume_Up"), False, None),
        (Hotkeys.Hotkey("Shift"), False, None),
        (Hotkeys.Hotkey("Tab", "", "1"), False, None),
    ],
)


def test_GameKeyValues(hotkey, allowModifiers, expected):
    assert Hotkeys.GameKeyValue(hotkey, allowModifiers) == expected


@pytest.fixture(autouse=True)
def _destroyParentlessFields():
    # Left to the garbage collector, a parentless HotkeyField can segfault it on Linux.
    yield
    app = QApplication.instance()
    if app is None:
        return
    for widget in app.topLevelWidgets():
        if isinstance(widget, HotkeyField):
            widget.deleteLater()
    app.sendPostedEvents(None, QEvent.Type.DeferredDelete)


def _GameField(qapp, default="b", allowModifiers=False, conflicts=None):
    field = HotkeyField(None, default, True, allowModifiers)
    field.SetValue(default)
    field.SetConflictChecker(lambda value: (conflicts or {}).get(value, ""))
    field.edit.StartListening()
    return field


@windowsLayout
def test_GameKeyFieldStoresAPlainKeyName(qapp):
    field = _GameField(qapp, default="Tab")
    _Tap(field.edit, 0x43)
    assert field.value() == "c"
    assert field.edit.text() == "C"


def test_GameKeyFieldNeverAddsAPassthroughPrefix(qapp):
    field = _GameField(qapp, default="F1")
    assert field.value() == "F1"
    _Tap(field.edit, VK_F6)
    assert field.value() == "F6"


def test_GameKeyFieldHasNoClearButtonButHasReset(qapp):
    field = _GameField(qapp, default="F1")
    field.SetValue("F2")
    assert field.clearButton.isHidden()
    field.resetButton.click()
    assert field.value() == "F1"


def test_GameKeyFieldRejectsModifiersNumpadAndCombinations(qapp):
    field = _GameField(qapp)
    _Tap(field.edit, VK_CTRL, VK_K)
    assert field.value() == "b"
    assert field.edit.listening
    assert "cannot be used" in field.warning.text()
    _Tap(field.edit, VK_NUMPAD3)
    assert field.value() == "b"
    _Tap(field.edit, VK_TAB, VK_1)
    assert field.value() == "b"
    _Tap(field.edit, VK_K)
    assert field.value() == "k"


def test_GameKeyFieldWithModifiersForTheModsToggle(qapp):
    field = _GameField(qapp, default="F6", allowModifiers=True)
    _Tap(field.edit, VK_CTRL, VK_F5)
    assert field.value() == "^F5"


def test_GameKeysClashWithHotkeysToo(qapp, tmp_path):
    editor = IniEditor(
        tmp_path / "game.conf",
        [
            SettingSection("GameKeySettings", GameKeySetting("bag", "Bag", default="b"), GameKeySetting("map", "Map", default="m")),
            SettingSection("HotkeySettings", HotkeySetting("Macro", "Macro", default="~F5")),
        ],
    )
    bag = editor._controls["GameKeySettings.bag"]
    bag.edit.StartListening()
    _Tap(bag.edit, 0x4D)
    assert editor.ValueOf("GameKeySettings.bag") == "b"
    assert "Map" in bag.warning.text()
    _Tap(bag.edit, VK_F5)
    assert editor.ValueOf("GameKeySettings.bag") == "b"
    assert "Macro" in bag.warning.text()


def test_BuildingFieldsNeverShowsAStrayWindow(qapp, tmp_path):
    _Editor(tmp_path)
    HotkeyField(None, "F1", True)
    HotkeyField(None, "F1", False)
    assert [w for w in QApplication.topLevelWidgets() if w.isVisible()] == []


@pytest.fixture(autouse=True)
def englishLayout(monkeypatch):
    monkeypatch.setattr(KeyNames, "KeyboardLanguageId", lambda: 0x0409)


def _Layout(monkeypatch, languageId, names):
    monkeypatch.setattr(KeyNames, "KeyboardLanguageId", lambda: languageId)
    monkeypatch.setattr(Hotkeys, "_WindowsKeyName", lambda vk, extended: names.get(vk, ""))


@pytest.fixture
def spanishLayout(monkeypatch):
    names = {0x22: "Av Pag", 0x63: "Numero 3", 0x09: "Tabulacion", 0x6F: "Tecla De Division", 0x14: "Bloq Mayus", 0x4B: "K"}
    _Layout(monkeypatch, 0x040A, names)


@windowsLayout
@pytest.mark.parametrize(
    "value, expected",
    [
        ("PgDn", "Av Pág"),
        ("Numpad3", "Número 3"),
        ("Tab", "Tabulación"),
        ("NumpadDiv", "Tecla de División"),
        ("CapsLock", "Bloq Mayús"),
        ("^+K", "Ctrl + Mayúsculas + K"),
        ("~XButton1", "Ratón 4"),
        ("Pause", "Pausa"),
    ],
)


def test_SpanishLayoutGetsAccentsAndTranslations(spanishLayout, value, expected):
    assert Hotkeys.Parse(value).Display() == expected


@windowsLayout
def test_AccentsComeFromQtTranslationsForOtherLanguages(monkeypatch):
    _Layout(monkeypatch, 0x040C, {0x0D: "Entree"})
    assert Hotkeys.Parse("Enter").Display() == "Entrée"
    assert Hotkeys.Parse("Pause").Display() == "Pause"


def test_LayoutsWithoutTranslationsKeepTheWindowsNames(monkeypatch):
    _Layout(monkeypatch, 0x0411, {0x22: "Page Down"})
    assert Hotkeys.Parse("PgDn").Display() == "Page Down"
    assert Hotkeys.Parse("^K").Display().startswith("Ctrl + ")


def test_LettersAreNeverTurnedIntoAccentedLetters(monkeypatch):
    _Layout(monkeypatch, 0x040A, {0x4E: "N", 0x41: "A", 0x43: "C"})
    assert [Hotkeys.Parse(letter).Display() for letter in "NAC"] == ["N", "A", "C"]
