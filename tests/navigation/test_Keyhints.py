import numpy as np
import pytest

from automaton_commons.gui.keyhints.KeyCapPainter import KeyCapPainter
from automaton_commons.gui.keyhints.KeyHints import KeyHints
from automaton_commons.screen.capture import LibScreen
from automaton_commons.screen.capture.LibScreen import AspectRatio
from automaton_commons.screen.markers.OcrMarker import OcrMarker
from automaton_commons.screen.markers.PixelMarker import PixelMarker
from automaton_commons.screen.navigation import TabKeys
from automaton_commons.utils.hotkeys.QoLKey import QoLKey
from zzz_automaton.ui_navigation.keyhints.agents.AgentListScreen import AgentListScreen
from zzz_automaton.ui_navigation.keyhints.agents.AgentScreen import AgentScreen
from zzz_automaton.ui_navigation.keyhints.agents.AgentTabs import AgentTabs
from zzz_automaton.ui_navigation.keyhints.BagScreens import BagScreens
from zzz_automaton.ui_navigation.keyhints.compendium import CompendiumList as CompendiumListModule
from zzz_automaton.ui_navigation.keyhints.compendium.CompendiumList import CompendiumList
from zzz_automaton.ui_navigation.keyhints.compendium.CompendiumScreen import CompendiumScreen
from zzz_automaton.ui_navigation.keyhints.equipment.DiscSlots import DiscSlots
from zzz_automaton.ui_navigation.keyhints.equipment.EquipGrids import EquipGrids
from zzz_automaton.ui_navigation.keyhints.KeyCaps import KeyCaps
from zzz_automaton.ui_navigation.Navigation import Back

SLOT_KEYS = ["1", "2", "3", "4", "5", "6", "7"]


@pytest.fixture
def qolKeys(monkeypatch):
    keys = {"qol_up": "i", "qol_left": "j", "qol_down": "k", "qol_right": "l", "qol_previous": "u", "qol_next": "o",
            "qol_main_action": "p"}
    monkeypatch.setattr(QoLKey, "Get", classmethod(lambda cls, iniKey, default: keys.get(iniKey, default)))
    return keys


def Labels(hint: dict) -> list[list[str]]:
    return [[cap["label"] for cap in row] for row in hint["rows"]]


def OcrText(marker) -> str:
    (ocr,) = [part for part in marker.markers if isinstance(part, OcrMarker)]
    return ocr.textId


def HasPixelCheck(marker) -> bool:
    return any(isinstance(part, PixelMarker) for part in marker.markers)


def HintAt(keySet, key: str):
    (hint,) = [hint for hint in keySet.Hints() if hint["rows"][0][0]["key"] == key]
    return hint["at"]


def test_WasdHintShowsTheConfiguredMovementKeys(qolKeys):
    hint = KeyCaps.WasdHint(EquipGrids.KEY_HINT)
    assert Labels(hint) == [["I"], ["J", "K", "L"]]
    assert [cap["arrow"] for cap in hint["rows"][1]] == ["left", "down", "right"]
    assert hint["style"] is KeyCaps.STYLE


def test_EquipGridsWalkWithTheConfiguredKeys(qolKeys):
    discs, wEngines, _, _ = EquipGrids.All()
    assert sorted(discs.Keys()) == ["i", "j", "k", "l"]
    assert (discs.name, wEngines.name) == ("Drive Discs", "W-Engines")
    assert (OcrText(discs.marker), OcrText(wEngines.marker)) == ("screen.dismantle", "screen.recycle")
    assert HasPixelCheck(discs.marker) and HasPixelCheck(wEngines.marker)
    assert discs.Hints() == wEngines.Hints()


def test_EquipGridsAreBuiltAgainOnEachCall(qolKeys):
    first = EquipGrids.All()[0]
    qolKeys["qol_up"] = "y"
    second = EquipGrids.All()[0]
    assert second is not first
    assert "y" in second.Keys()
    assert Labels(second.Hints()[0])[0] == ["Y"]


def test_DiscScreenKeysReplaceEnhanceAndPickSlots(qolKeys):
    discs, _, actions, _ = EquipGrids.All()
    assert actions.marker is discs.marker
    assert sorted(actions.Keys()) == SLOT_KEYS + ["o", "p"]
    assert actions.buttons["o"] is EquipGrids.REPLACE_BUTTON
    assert actions.buttons["p"] is EquipGrids.ENHANCE_BUTTON
    assert HintAt(actions, "o") is EquipGrids.REPLACE_HINT
    assert HintAt(actions, "p") is EquipGrids.ENHANCE_HINT
    assert HintAt(actions, "3") is DiscSlots.CAP_3
    assert actions.buttons["3"] is DiscSlots.SLOT_3


def test_WEngineScreenHasTheDiscScreenButtonsAndSlots(qolKeys):
    _, wEngines, discs, actions = EquipGrids.All()
    assert actions.marker is wEngines.marker
    assert actions.buttons == discs.buttons
    assert HintAt(actions, "o") is EquipGrids.REPLACE_HINT
    assert HintAt(actions, "p") is EquipGrids.ENHANCE_HINT
    assert HintAt(actions, "6") is DiscSlots.CAP_6


def test_AgentSwitchClicksPreviousAndNext(qolKeys):
    switch, _, _ = AgentScreen.All()
    assert switch.buttons == {"u": AgentScreen.PREVIOUS_AGENT, "o": AgentScreen.NEXT_AGENT}
    assert [Labels(hint) for hint in switch.Hints()] == [[["U"]], [["O"]]]


def test_EquipmentTabPicksDiscSlots(qolKeys):
    _, slots, _ = AgentScreen.All()
    assert slots.buttons == DiscSlots.Buttons()
    assert [Labels(hint) for hint in slots.Hints()] == [[[key]] for key in SLOT_KEYS]
    assert [HintAt(slots, key) for key in SLOT_KEYS] == list(DiscSlots.HintPositions().values())


@pytest.fixture
def tabClicks(monkeypatch):
    clicks = []
    monkeypatch.setattr(TabKeys, "MouseClick", lambda button, x, y, count, speed: clicks.append(x))
    for index, tab in enumerate((AgentTabs.BASE_STATS, AgentTabs.SKILLS, AgentTabs.EQUIPMENT)):
        monkeypatch.setattr(tab, "GetCoords", lambda x=index: [x, 0])
    return clicks


def OpenOn(monkeypatch, openPixel) -> None:
    for pixel in (AgentTabs.BASE_STATS_OPEN, AgentTabs.SKILLS_OPEN, AgentTabs.EQUIPMENT_OPEN):
        monkeypatch.setattr(pixel, "Wait", lambda timeout, variation, log, shown=(pixel is openPixel): shown)


def ShowAgentBar(monkeypatch, shown: bool) -> None:
    for pixel in (AgentScreen.BAR_RIM, AgentScreen.BAR):
        monkeypatch.setattr(pixel, "Wait", lambda timeout, variation, log: shown)


def test_AgentTabsUseTheConfiguredLeftAndRightKeys(qolKeys):
    _, _, tabs = AgentScreen.All()
    assert sorted(tabs.Keys()) == ["j", "l"]
    assert [Labels(hint) for hint in tabs.Hints()] == [[["J"]], [["L"]]]


# No OCR: the Base Stats label is dark on yellow while its tab is open, and misread OCR made the hints blink.
@pytest.mark.parametrize("openIndex", [0, 1, 2])
def test_AgentScreenIsRecognizedOnEveryTabByPixels(qolKeys, monkeypatch, openIndex):
    switch, slots, tabs = AgentScreen.All()
    opens = (AgentTabs.BASE_STATS_OPEN, AgentTabs.SKILLS_OPEN, AgentTabs.EQUIPMENT_OPEN)
    monkeypatch.setattr(Back.NORMAL, "Wait", lambda timeout, variation, log: True)
    ShowAgentBar(monkeypatch, True)
    OpenOn(monkeypatch, opens[openIndex])
    assert switch.IsOnScreen() and tabs.IsOnScreen()
    assert switch.marker is tabs.marker
    assert bool(slots.IsOnScreen()) == (openIndex == 2)


def test_AgentScreenNeedsAnOpenTab(qolKeys, monkeypatch):
    switch, _, _ = AgentScreen.All()
    monkeypatch.setattr(Back.NORMAL, "Wait", lambda timeout, variation, log: True)
    ShowAgentBar(monkeypatch, True)
    OpenOn(monkeypatch, None)
    assert not switch.IsOnScreen()


# A yellow spot under a tab highlight (the battle pass "Claim All") is not the agent screen without its agent bar.
def test_AgentScreenNeedsTheAgentBar(qolKeys, monkeypatch):
    switch, slots, tabs = AgentScreen.All()
    monkeypatch.setattr(Back.NORMAL, "Wait", lambda timeout, variation, log: True)
    ShowAgentBar(monkeypatch, False)
    OpenOn(monkeypatch, AgentTabs.EQUIPMENT_OPEN)
    assert not (switch.IsOnScreen() or slots.IsOnScreen() or tabs.IsOnScreen())


def MarkerPixels(marker) -> list:
    if hasattr(marker, "markers"):
        return [pixel for part in marker.markers for pixel in MarkerPixels(part)]
    if hasattr(marker, "pixels"):
        return [pixel for part in marker.pixels for pixel in MarkerPixels(part)]
    if hasattr(marker, "members"):
        return [pixel for part in marker.members for pixel in MarkerPixels(part)]
    return [marker]


# While the status overlay is off the caps are capturable, and a marker pixel under one made the hints blink.
@pytest.mark.parametrize("size", [(3440, 1440), (2560, 1080)])
def test_AgentScreenMarkersStayClearOfItsOwnCaps(qolKeys, qapp, monkeypatch, size):
    monkeypatch.setattr(LibScreen, "_GameWinTitle", lambda: "game")
    monkeypatch.setattr(LibScreen, "WinGetClientPos", lambda title: (0, 0, *size))
    sets = AgentScreen.All()
    scale = size[1] / KeyHints.BASE_HEIGHT
    caps = []
    for screenSet in sets:
        for hint in screenSet.Hints():
            width, height = KeyCapPainter.Measure(hint, scale)
            x, y = hint["at"].GetCoords()
            caps.append((x - (width / 2), y - (height / 2), x + (width / 2), y + (height / 2)))
    for screenSet in sets:
        for pixel in MarkerPixels(screenSet.marker):
            x, y = pixel.GetCoords()
            covered = [cap for cap in caps if (cap[0] <= x <= cap[2]) and (cap[1] <= y <= cap[3])]
            assert covered == [], f"{pixel.name} at {x},{y} is under a cap"


def test_AgentTabsStepToTheNeighbourTabAndWrap(qolKeys, tabClicks, monkeypatch):
    _, _, tabs = AgentScreen.All()
    OpenOn(monkeypatch, AgentTabs.SKILLS_OPEN)
    tabs.Keys()["l"]()
    tabs.Keys()["j"]()
    OpenOn(monkeypatch, AgentTabs.EQUIPMENT_OPEN)
    tabs.Keys()["l"]()
    OpenOn(monkeypatch, AgentTabs.BASE_STATS_OPEN)
    tabs.Keys()["j"]()
    assert tabClicks == [2, 0, 0, 2]


def test_AgentTabsDoNothingWhileNoTabIsHighlighted(qolKeys, tabClicks, monkeypatch):
    _, _, tabs = AgentScreen.All()
    OpenOn(monkeypatch, None)
    tabs.Keys()["l"]()
    assert tabClicks == []


def test_BagWalksItsGridStepsCategoriesAndViews(qolKeys, tabClicks, monkeypatch):
    grid, categories, view = BagScreens.All()
    assert sorted(grid.Keys()) == ["i", "j", "k", "l"]
    assert (grid.columns, grid.rows) == ({AspectRatio.U: 13, AspectRatio.W: 9}, 4)
    assert sorted(categories.Keys()) == ["o", "u"]
    assert view.buttons == {"p": BagScreens.VIEW}
    assert HintAt(view, "p") is BagScreens.VIEW_HINT
    assert view.marker is not grid.marker

    opens = (BagScreens.W_ENGINES_OPEN, BagScreens.DRIVE_DISCS_OPEN, BagScreens.MATERIALS_OPEN, BagScreens.KEY_ITEMS_OPEN)
    for index, tab in enumerate((BagScreens.W_ENGINES, BagScreens.DRIVE_DISCS, BagScreens.MATERIALS, BagScreens.KEY_ITEMS)):
        monkeypatch.setattr(tab, "GetCoords", lambda x=index: [x, 0])
    for pixel in opens:
        monkeypatch.setattr(pixel, "Wait", lambda timeout, variation, log, shown=(pixel is opens[3]): shown)
    categories.Keys()["o"]()
    categories.Keys()["u"]()
    assert tabClicks == [0, 2]


@pytest.mark.parametrize(("layout", "wrapTo"), [(0, 4), (1, 3)])
def test_CompendiumStepsItsTabs(qolKeys, tabClicks, monkeypatch, layout, wrapTo):
    tabs = CompendiumScreen.All()[layout]
    assert sorted(tabs.Keys()) == ["o", "u"]
    assert [Labels(hint) for hint in tabs.Hints()] == [[["U"]], [["O"]]]
    opens = [openPixel for openPixel, _ in tabs.tabs]
    for index, (_, tab) in enumerate(tabs.tabs):
        monkeypatch.setattr(tab, "GetCoords", lambda x=index: [x, 0])
    for pixel in opens:
        monkeypatch.setattr(pixel, "Wait", lambda timeout, variation, log, shown=(pixel is opens[0]): shown)
    tabs.Keys()["u"]()
    tabs.Keys()["o"]()
    assert tabClicks == [wrapTo, 1]


def Column(*runs) -> np.ndarray:
    # 827 rows of grey with (first, last, BGR) runs painted in, shaped like a 1 px wide BGRx capture.
    pixels = np.full((827, 1, 4), 80, dtype=np.uint8)
    for first, last, colour in runs:
        pixels[first:(last + 1), 0, :3] = colour
    return pixels


BLUE = (240, 110, 30)
ORANGE = (20, 100, 250)
YELLOW = (0, 204, 254)


def test_CompendiumListFindsABoxSplitByTextAndItsTimerBar():
    pixels = Column((6, 104, BLUE), (130, 148, BLUE), (6, 50, BLUE))
    assert CompendiumList.FindBox(pixels[:, 0, :3].astype(int), 1.0) == (6, 148)
    combat = Column((6, 106, BLUE), (109, 150, ORANGE))
    assert CompendiumList.FindBox(combat[:, 0, :3].astype(int), 1.0) == (6, 150)
    # Recorded in game: a selected entry's bar is yellow unless it runs out soon; the next entry's bar is far below.
    yellow = Column((152, 251, BLUE), (253, 294, YELLOW), (414, 430, YELLOW))
    assert CompendiumList.FindBox(yellow[:, 0, :3].astype(int), 1.0) == (152, 294)


def test_CompendiumListIgnoresShortBlueMarks():
    pixels = Column((300, 320, BLUE))
    assert CompendiumList.FindBox(pixels[:, 0, :3].astype(int), 1.0) is None


@pytest.fixture
def listClicks(monkeypatch):
    clicks = []
    monkeypatch.setattr(CompendiumList.PROBE_TOP, "GetCoords", lambda: [1012, 430])
    monkeypatch.setattr(CompendiumList.PROBE_BOTTOM, "GetCoords", lambda: [1012, 1256])
    monkeypatch.setattr(CompendiumList.COLUMN_CENTER, "GetCoords", lambda: [841, 430])
    monkeypatch.setattr(CompendiumListModule, "MouseClick",
                        lambda button, x, y, count, speed=None: clicks.append((button, x, y)))
    return clicks


def ShowColumn(monkeypatch, pixels) -> None:
    monkeypatch.setattr(CompendiumListModule.ScreenSnapshot, "AreaPixels", classmethod(lambda cls, x, y, w, h: pixels))


def test_CompendiumListClicksTheEntryBelowAndScrollsUpPastTheTop(qolKeys, listClicks, monkeypatch):
    _, _, entries = CompendiumScreen.All()
    assert sorted(entries.Keys()) == ["i", "k"]
    ShowColumn(monkeypatch, Column((6, 148, BLUE)))
    entries.Keys()["k"]()
    entries.Keys()["i"]()
    assert listClicks == [("left", 841, 618), ("WheelUp", 841, 843)]


def test_CompendiumListSelectsTheEntryAboveAndScrollsDownPastTheBottom(listClicks, monkeypatch):
    entries = CompendiumList("test", None, "w", "s", KeyCaps.STYLE)
    ShowColumn(monkeypatch, Column((700, 820, BLUE)))
    entries.Step(-1)
    entries.Step(1)
    assert listClicks == [("left", 841, 1090), ("WheelDown", 841, 843)]


def test_CompendiumListDoesNothingWithoutAHighlightedEntry(listClicks, monkeypatch):
    ShowColumn(monkeypatch, Column())
    CompendiumList("test", None, "w", "s", KeyCaps.STYLE).Step(1)
    assert listClicks == []


def test_AgentListOpensBaseSkillsAndEquipment(qolKeys):
    (buttons,) = AgentListScreen.All()
    assert buttons.buttons == {"r": AgentListScreen.BASE_BUTTON, "t": AgentListScreen.SKILLS_BUTTON,
                               "p": AgentListScreen.EQUIPMENT_BUTTON}
    assert HintAt(buttons, "p") is AgentListScreen.EQUIPMENT_HINT
    assert buttons.marker.pixels[0] is Back.NORMAL
