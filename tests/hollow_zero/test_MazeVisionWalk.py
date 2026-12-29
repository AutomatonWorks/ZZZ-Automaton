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
def test_KeysAreLetGoBeforeTheCharacterSprints(monkeypatch):
    sent, clock = [], [0]
    monkeypatch.setattr(Module, "Send", sent.append)
    monkeypatch.setattr(Module, "Sleep", lambda ms: None)
    monkeypatch.setattr(Module, "TickCount", lambda: clock[0])
    walker = Module._Host(MazeCombat.THREAT_ALERT, MazeCombat.ALERT_VARIATION)
    for clock[0], keys in ((0, "w"), (Module.SPURT_MS - 1, "wd"), (Module.SPURT_MS, "wd"), (Module.SPURT_MS + 100, "wd")):
        walker.Hold(keys)
    assert sent == ["{w down}", "{d down}", "{w up}", "{d up}", "{w down}", "{d down}"]


@pytest.mark.usefixtures("host")
def test_TheBannerIsSeenAndARedSpotIsNot():
    walker = Module._Host(MazeCombat.THREAT_ALERT, MazeCombat.ALERT_VARIATION)
    picture = np.zeros((1440, 3440, 3), np.uint8)
    top, left = walker._y1, walker._x1
    picture[top: top + 5, left: left + 5] = (0x10, 0x10, 0xE8)
    assert not walker.Arrived(picture)
    picture[top: top + 60, left: left + 40] = (0x10, 0x10, 0xE8)
    assert walker.Arrived(picture)


# Half the size of the icon's oval, measured on a 2560x1600 screen
OVAL_1600 = (653.3, 584.2)
ICON_HALF = 27


@pytest.mark.parametrize(("width", "height"), [(2560, 1600), (1920, 1200)])
def test_TheWholeOvalIsSearchedOn1610(gameScreen, width, height):
    gameScreen(np.zeros((height, width, 4), np.uint8))
    left, top, right, bottom = MazeVisionWalk._IconArea()
    assert left <= (1280 - OVAL_1600[0] - ICON_HALF)
    assert right >= (1280 + OVAL_1600[0] + ICON_HALF)
    assert top <= (720 - OVAL_1600[1] - ICON_HALF)
    assert bottom >= (720 + OVAL_1600[1] + ICON_HALF)


@pytest.mark.parametrize(("width", "height", "shape"), [(2560, 1600, 1.118), (1920, 1200, 1.118), (3440, 1440, 1.431)])
def test_TheOvalHasTheShapeOfTheScreen(gameScreen, width, height, shape):
    gameScreen(np.zeros((height, width, 4), np.uint8))
    assert MazeVisionWalk._Rig().ovalSquash == pytest.approx(shape)


def test_TheLabelGlyphsHoldEveryDigitAndTheUnit():
    with np.load(Module.LABEL_GLYPHS) as glyphs:
        assert set(glyphs.files) == {*"0123456789", "m"}
