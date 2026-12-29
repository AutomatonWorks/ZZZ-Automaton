from unittest.mock import Mock

import numpy as np
import pytest

from automaton_commons.utils.macros.DryRun import DryRun
from zzz_automaton.login import CheckInEvent as eventModule
from zzz_automaton.login import LoginManager as login
from zzz_automaton.login.CheckInEvent import CheckInEvent
from zzz_automaton.ui_navigation.Navigation import Confirm

# B, G, R
YELLOW = (0x00, 0xDA, 0xF9)
LIME = (0x00, 0xBF, 0xA0)
CLAIMED = (0x6E, 0x6E, 0x6E)
RED = (0x00, 0x1C, 0xC0)
GREEN = (0x0D, 0xCC, 0x00)

# window size, last card's left edge and width, strip's top and bottom, back button
LAYOUTS = [
    ((2560, 1080), 2153, 212, (757, 808), (115, 60)),
    ((3440, 1440), 2884, 283, (1010, 1078), (155, 80)),
    ((1920, 1080), 1623, 212, (757, 808), (115, 60)),
    ((1920, 1200), 1623, 212, (817, 868), (115, 60)),
    ((2560, 1600), 2164, 283, (1090, 1158), (155, 80)),
    ((3840, 2160), 3246, 424, (1515, 1617), (232, 120)),
]

# the events with two rows of cards: window size, card's left edge and width, strip's top and bottom, back button
STACKED = [
    ((3440, 1440), 2062, 304, (725, 784), (155, 80)),
    ((3440, 1440), 2395, 304, (1083, 1141), (155, 80)),
    ((3440, 1440), 3062, 272, (1083, 1141), (155, 80)),
    ((2560, 1080), 1782, 226, (812, 856), (115, 60)),
    ((1920, 1080), 1100, 226, (544, 588), (115, 60)),
    ((1920, 1200), 1100, 226, (872, 916), (115, 60)),
    ((3840, 2160), 2200, 456, (1625, 1711), (232, 120)),
]


def _Screen(layout, stripColor):
    (width, height), left, cardWidth, (top, bottom), (backX, backY) = layout
    pixels = np.full((height, width, 4), 0x90, dtype=np.uint8)
    pixels[top:bottom, left:(left + cardWidth), :3] = stripColor
    # the "Claim x03" on it
    middle = left + (cardWidth // 2)
    pixels[(top + 14):(bottom - 14), (middle - (cardWidth // 4)):(middle + (cardWidth // 4)):2, :3] = 0
    pixels[(backY - 2):(backY + 3), (backX - 2):(backX + 3), :3] = RED
    return pixels


@pytest.mark.parametrize("layout", LAYOUTS + STACKED, ids=lambda layout: "x".join(map(str, layout[0])))
@pytest.mark.parametrize("color", [YELLOW, LIME], ids=["yellow", "lime"])
def test_FindsTheStripToClaim(gameScreen, layout, color):
    gameScreen(_Screen(layout, color))
    x, y = CheckInEvent.FindClaim()
    _, left, cardWidth, (top, bottom), _ = layout
    assert abs(x - (left + (cardWidth // 2))) <= (cardWidth // 4)
    assert top < y < bottom
    assert CheckInEvent.BACK.Wait(1)


@pytest.mark.parametrize("layout", LAYOUTS + STACKED, ids=lambda layout: "x".join(map(str, layout[0])))
def test_ClaimedStripsAreNotClicked(gameScreen, layout):
    gameScreen(_Screen(layout, CLAIMED))
    assert CheckInEvent.FindClaim() is None


def test_YellowSpotNarrowerThanACardIsNotAStrip(gameScreen):
    pixels = _Screen(LAYOUTS[2], CLAIMED)
    pixels[700:900, 700:780, :3] = YELLOW
    gameScreen(pixels)
    assert CheckInEvent.FindClaim() is None


@pytest.fixture
def game(gameScreen, monkeypatch):
    """An event with a reward: the strip opens the Obtained popup, and each Esc goes back one screen."""
    layout = LAYOUTS[2]
    claimable = _Screen(layout, YELLOW)
    claimed = _Screen(layout, CLAIMED)
    obtained = np.zeros_like(claimed)
    obtained[725:735, 845:855, :3] = GREEN
    world = np.zeros_like(claimed)
    world[81:86, 1822:1827, :3] = 0xFF
    state = {"screen": "claimable", "log": [], "ignoredEsc": 0, "behind": "world"}
    screens = {"claimable": claimable, "claimed": claimed, "obtained": obtained, "world": world,
               "loading": np.zeros_like(claimed)}

    def Go(name):
        state["screen"] = name
        gameScreen(screens[name])

    def Click(position, *args, **kwargs):
        state["log"].append("claim")
        if state["screen"] == "claimable":
            Go("obtained")

    def SendKey(key):
        state["log"].append(key)
        if state["ignoredEsc"] > 0:
            state["ignoredEsc"] -= 1
        else:
            Go("claimed" if (state["screen"] == "obtained") else state["behind"])

    monkeypatch.setattr(eventModule, "Click", Click)
    monkeypatch.setattr(eventModule, "SendKey", SendKey)
    monkeypatch.setattr(eventModule, "ESC_RETRY_MS", 1)
    monkeypatch.setattr(eventModule, "STRIP_READY_MS", 1)
    monkeypatch.setattr(login, "Click", Click)
    state["Go"] = Go
    Go("claimable")
    return state


def test_ClaimsBeforeLeavingTheEvent(game):
    assert login.LoginManager.AnswerWorldPopup(0)
    assert game["log"] == ["claim", "Esc", "Esc"]
    assert game["screen"] == "world"


def test_EscIsRepeatedWhileTheGameIgnoresIt(game):
    game["ignoredEsc"] = 2
    assert login.LoginManager.AnswerWorldPopup(0)
    assert game["log"] == ["claim"] + (["Esc"] * 4)
    assert game["screen"] == "world"


def test_EventBehindTheFirstIsClaimedToo(game):
    game["behind"] = "loading"
    assert login.LoginManager.AnswerWorldPopup(0)
    assert game["log"] == ["claim", "Esc", "Esc"]
    game["Go"]("claimable")
    game["behind"] = "world"
    game["log"].clear()
    assert login.LoginManager.AnswerWorldPopup(0)
    assert game["log"] == ["claim", "Esc", "Esc"]


def test_EventWithNothingToClaimIsLeft(game):
    game["Go"]("claimed")
    assert login.LoginManager.AnswerWorldPopup(0)
    assert game["log"] == ["Esc"]


def test_NothingIsPressedWithoutAnEvent(game):
    game["Go"]("world")
    assert not login.LoginManager.AnswerWorldPopup(0)
    assert game["log"] == []


def test_UnknownScreenOverTheHudIsClickedAway(game, monkeypatch):
    game["Go"]("world")
    looks = []

    def WaitLoginProgress(timeout):
        looks.append(game["screen"])
        if len(looks) == 1:
            game["Go"]("loading")
            return login.Game.PHONE_CIRCLE
        return login.Game.PHONE_CIRCLE if (game["screen"] == "world") else ""

    def ClickAway(*args, **kwargs):
        game["log"].append("click")
        game["Go"]("world")

    monkeypatch.setattr(login.LoginManager, "WORLD_POPUP_MS", 1)
    monkeypatch.setattr(login.LoginManager, "WaitLoginProgress", WaitLoginProgress)
    monkeypatch.setattr(login.LoginManager, "ExitIfGameClosed", Mock())
    monkeypatch.setattr(login.LoginManager, "StopIfLoginLimited", Mock())
    monkeypatch.setattr(login, "Click", ClickAway)
    assert login.LoginManager._ContinueLogin(True)
    assert game["log"] == ["click"]
    assert game["screen"] == "world"


def test_BlindClickSparesAnOpenEvent(game):
    login.LoginManager.AdvanceLogin()
    assert game["log"] == []
    game["Go"]("world")
    login.LoginManager.AdvanceLogin()
    assert game["log"] == ["claim"]


def test_DryRunLeavesTheRewardUnclaimed(game, monkeypatch):
    monkeypatch.setattr(DryRun, "active", True)
    monkeypatch.setattr(DryRun, "skipped", [])
    assert login.LoginManager.AnswerWorldPopup(0)
    assert game["log"] == ["Esc"]
    assert DryRun.skipped[0]["what"] == "claim the login event reward"


def test_ResumePromptIsStillDeclined(host, monkeypatch):
    decline = Mock(return_value=True)
    monkeypatch.setattr(Confirm.OPTIONS_2, "Wait", Mock(return_value=[1, 1]))
    monkeypatch.setattr(Confirm, "CancelOptions2", decline)
    assert login.LoginManager.AnswerWorldPopup(0)
    decline.assert_called_once()
