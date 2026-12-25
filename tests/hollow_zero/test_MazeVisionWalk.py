import numpy as np
import pytest

from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.hollow_zero.maze import MazeVisionWalk as Module
from zzz_automaton.hollow_zero.maze.MazeVisionWalk import MazeVisionWalk
from zzz_automaton.hollow_zero.MazeCombat import MazeCombat
from zzz_automaton.hollow_zero.MazeFight import MazeFight


@pytest.fixture
def steps(monkeypatch):
    """MazeCombat with every action replaced by its name in this list."""
    done = []
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level=None: None))
    monkeypatch.setattr(MazeCombat, "FollowRoute", classmethod(lambda cls, route: done.append("route")))
    monkeypatch.setattr(MazeCombat, "RestartFight", classmethod(lambda cls: done.append("restart")))
    monkeypatch.setattr(MazeCombat, "ApproachWithRestarts", classmethod(lambda cls: done.append("dot")))
    monkeypatch.setattr(MazeCombat, "lastFightEnd", 0)
    monkeypatch.setattr(MazeFight, "Run", lambda *args: True)
    monkeypatch.setattr(MazeVisionWalk, "IsReady", classmethod(lambda cls: True))
    return done


def _Vision(monkeypatch, steps, *arrives):
    results = iter(arrives)

    def Walk(cls, banner, variation):
        steps.append("vision")
        return next(results)

    monkeypatch.setattr(MazeVisionWalk, "Walk", classmethod(Walk))


def _Fight(monkeypatch, route):
    monkeypatch.setattr(MazeCombat, "route", route)
    MazeCombat.Run()


def test_TheSecondBossIsReachedByVision(monkeypatch, steps):
    _Vision(monkeypatch, steps, True)
    _Fight(monkeypatch, MazeCombat.BOSS_ROUTES[2])
    assert steps == ["vision"]


def test_AFailedVisionWalkStartsOverAndThenTakesTheRoute(monkeypatch, steps):
    _Vision(monkeypatch, steps, False, False)
    _Fight(monkeypatch, MazeCombat.BOSS_ROUTES[2])
    assert steps == ["vision", "restart", "vision", "restart", "route"]


def test_WithoutThePackTheRouteIsTaken(monkeypatch, steps):
    monkeypatch.setattr(MazeVisionWalk, "IsReady", classmethod(lambda cls: False))
    _Fight(monkeypatch, MazeCombat.BOSS_ROUTES[2])
    assert steps == ["route"]


def test_OtherStagesDoNotUseVision(monkeypatch, steps):
    _Fight(monkeypatch, MazeCombat.BOSS_ROUTES[1])
    _Fight(monkeypatch, False)
    assert steps[0] == "route"
    assert "vision" not in steps


@pytest.mark.usefixtures("host")
def test_HoldOnlySendsTheKeysThatChange(monkeypatch):
    sent = []
    monkeypatch.setattr(Module, "Send", sent.append)
    walker = Module._Host(MazeCombat.THREAT_ALERT, MazeCombat.ALERT_VARIATION)
    for keys in ("w", "wd", "wd", "d", ""):
        walker.Hold(keys)
    assert sent == ["{w down}", "{d down}", "{w up}", "{d up}"]


@pytest.mark.usefixtures("host")
def test_TheBannerIsSeenAndARedSpotIsNot():
    walker = Module._Host(MazeCombat.THREAT_ALERT, MazeCombat.ALERT_VARIATION)
    picture = np.zeros((1440, 3440, 3), np.uint8)
    top, left = walker._y1, walker._x1
    picture[top: top + 5, left: left + 5] = (0x10, 0x10, 0xE8)
    assert not walker.Arrived(picture)
    picture[top: top + 60, left: left + 40] = (0x10, 0x10, 0xE8)
    assert walker.Arrived(picture)


def test_TheLabelGlyphsHoldEveryDigitAndTheUnit():
    with np.load(Module.LABEL_GLYPHS) as glyphs:
        assert set(glyphs.files) == {*"0123456789", "m"}
