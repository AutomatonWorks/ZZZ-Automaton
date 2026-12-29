import numpy as np
import pytest

from zzz_automaton.hollow_zero.maze.ThreatBanner import ThreatBanner
from zzz_automaton.hollow_zero.MazeCombat import MazeCombat

RED = (0x10, 0x10, 0xE8)
SCREENS = [(3440, 1440), (3840, 2160), (2560, 1600), (1920, 1080)]


def _Screen(width, height):
    return np.zeros((height, width, 4), np.uint8)


def _Paint(picture, share):
    left, top = ThreatBanner.ALERT.Get().GetTopLeftCoords()
    right, bottom = ThreatBanner.ALERT.Get().GetBottomRightCoords()
    rows = max(1, round((bottom - top) * share))
    picture[top: top + rows, left: right, :3] = RED


@pytest.mark.parametrize(("width", "height"), SCREENS)
def test_SparksDoNotStartTheFight(gameScreen, monkeypatch, width, height):
    picture = _Screen(width, height)
    gameScreen(picture)
    left, top = ThreatBanner.ALERT.Get().GetTopLeftCoords()
    picture[top + 20: top + 23, left + 20: left + 25, :3] = RED
    gameScreen(picture)
    monkeypatch.setattr(MazeCombat, "fightStarted", False)
    assert not MazeCombat.BannerSeen()
    assert not ThreatBanner.IsIn(picture)


@pytest.mark.parametrize(("width", "height"), SCREENS)
def test_TheBannerStartsTheFight(gameScreen, monkeypatch, width, height):
    picture = _Screen(width, height)
    gameScreen(picture)
    _Paint(picture, 0.11)
    gameScreen(picture)
    monkeypatch.setattr(MazeCombat, "fightStarted", False)
    assert MazeCombat.BannerSeen()
    assert ThreatBanner.IsIn(picture)
