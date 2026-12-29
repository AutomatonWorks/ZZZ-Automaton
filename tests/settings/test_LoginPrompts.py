from unittest.mock import Mock

import numpy as np
import pytest

from automaton_commons.utils.login.LoginCore import DownloadFailed, ReconnectFailed
from zzz_automaton.login import LoginManager as login
from zzz_automaton.ui_navigation.Navigation import Confirm

# B, G, R
RED = (0x00, 0x00, 0xCB)
YELLOW = (0x00, 0xD7, 0xB0)
GREEN = (0x0D, 0xCC, 0x00)
GREY = 0xB2
WHITE = 0xFF

SIZES = [(3440, 1440), (2560, 1080), (1920, 1080), (2560, 1440), (1920, 1200)]


# The icons are centred 346 and 57 px (at 1440p) from the middle of the screen, measured on a 3440x1440 capture.
def _Popup(size, left, right, y=870, text=WHITE):
    width, height = size
    scale = height / 1440 if ((width, height) != (1920, 1200)) else 0.75
    pixels = np.full((height, width, 4), 0x10, dtype=np.uint8)
    for offset, color in ((-346, left), (57, right)):
        x = int((width / 2) + (offset * scale))
        top = int((height / 2) + ((y - 720) * scale))
        half = int(12 * scale)
        pixels[(top - half):(top + half), (x - half):(x + half), :3] = color
    # a white title, and under it the body
    for top, bottom, color in ((655, 686, WHITE), (724, 752, text)):
        rows = slice(*(int((height / 2) + ((edge - 720) * scale)) for edge in (top, bottom)))
        reach = int(400 * scale)
        pixels[rows, ((width // 2) - reach):((width // 2) + reach):2, :3] = color
    return pixels


@pytest.fixture
def clicks(monkeypatch):
    clicked = []
    monkeypatch.setattr(login, "ClickWhile", lambda target, *args, **kwargs: clicked.append(target))
    monkeypatch.setattr(login.LoginManager, "reconnects", 0)
    monkeypatch.setattr(login.LoginManager, "downloads", 0)
    monkeypatch.setattr(login.LoginManager, "PROMPT_SETTLE_MS", 1)
    return clicked


@pytest.mark.parametrize("size", SIZES, ids=lambda size: "x".join(map(str, size)))
def test_DownloadIsAcceptedAndIsNotMaintenance(gameScreen, clicks, size):
    gameScreen(_Popup(size, RED, YELLOW, text=GREY))
    assert not login.LoginManager.IsInMaintenance()
    assert login.LoginManager.AnswerWorldPopup(0)
    assert clicks == [login.LoginManager.YELLOW_RIGHT]


@pytest.mark.parametrize("size", SIZES, ids=lambda size: "x".join(map(str, size)))
def test_LostConnectionIsReconnected(gameScreen, clicks, monkeypatch, size):
    decline = Mock()
    monkeypatch.setattr(Confirm, "CancelOptions2", decline)
    gameScreen(_Popup(size, YELLOW, GREEN, 836))
    assert login.LoginManager.AnswerWorldPopup(0)
    assert clicks == [Confirm.OPTIONS_2]
    decline.assert_not_called()


def test_ResumePromptIsNeitherOfThem(gameScreen, clicks, monkeypatch):
    decline = Mock(return_value=True)
    monkeypatch.setattr(Confirm, "CancelOptions2", decline)
    gameScreen(_Popup(SIZES[0], RED, GREEN))
    assert login.LoginManager.AnswerWorldPopup(0)
    decline.assert_called_once()
    assert clicks == []


@pytest.mark.parametrize("y", [836, 870, 892])
@pytest.mark.parametrize("size", SIZES, ids=lambda size: "x".join(map(str, size)))
def test_MaintenanceStopsTheLoginWithoutAClick(gameScreen, clicks, monkeypatch, size, y):
    click = Mock()
    monkeypatch.setattr(login, "Click", click)
    monkeypatch.setattr(login.LoginManager, "ExitIfGameClosed", Mock())
    gameScreen(_Popup(size, RED, YELLOW, y))
    assert not login.LoginManager._ContinueLogin(True)
    assert clicks == []
    click.assert_not_called()


@pytest.mark.parametrize(("left", "right", "error"), [(YELLOW, GREEN, ReconnectFailed), (RED, YELLOW, DownloadFailed)])
def test_LoginStopsWhenThePromptIsBackAfterThreeAnswers(gameScreen, clicks, monkeypatch, left, right, error):
    monkeypatch.setattr(login.LoginManager, "WaitLoginProgress", lambda timeout: "")
    monkeypatch.setattr(login.LoginManager, "ExitIfGameClosed", Mock())
    gameScreen(_Popup(SIZES[0], left, right, text=GREY))
    with pytest.raises(error) as stopped:
        login.LoginManager._ContinueLogin(True)
    assert len(clicks) == 3
    assert str(stopped.value).endswith(".")
