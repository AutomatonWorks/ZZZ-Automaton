from itertools import combinations

import pytest

import zzz_automaton.hollow_zero.maze.MazeNearMatch as NearMatchModule
from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.hollow_zero.maze.MazeBoard import MazeBoard
from zzz_automaton.hollow_zero.maze.MazeIdentifier import MazeIdentifier
from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
from zzz_automaton.hollow_zero.maze.MazeNearMatch import MazeNearMatch
from zzz_automaton.hollow_zero.maze.Mazes import Maze
from zzz_automaton.hollow_zero.MazeEvents import MazeEvents

# Boards from a real run that got stuck on them
START_HIDDEN_LED = "POOOOOO...OOOOOO....O.OOO"
START_FALSE_DOTS = "POOOOOO...OOOOOO....OPP.O"
BEFORE_BOSS_FALSE_LED = "O.OOOOOOOOO.OOOPO.O.OOOOO"
REWARD_SCREEN = ".P.PP....P....P.........."

FLOORS = [Maze.FLOOR_1_A, Maze.FLOOR_1_B, Maze.FLOOR_1_C, Maze.FLOOR_2_A, Maze.FLOOR_2_B]


@pytest.fixture
def screen(monkeypatch):
    state = {"now": 100000, "pattern": "", "dismissed": 0}

    def Dismiss(cls):
        state["dismissed"] += 1

    def Read(cls):
        return [list(state["pattern"][start:(start + 5)]) for start in range(0, 25, 5)]
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))
    monkeypatch.setattr(NearMatchModule, "TickCount", lambda: state["now"])
    monkeypatch.setattr(LibBattle, "IsInBattle", classmethod(lambda cls, timeout: False))
    monkeypatch.setattr(MazeBoard.SKIP_ICON, "Wait", lambda *args: True)
    monkeypatch.setattr(MazeBoard, "ReadBoard", classmethod(Read))
    monkeypatch.setattr(MazeBoard, "ReadRestAreaBoard", classmethod(lambda cls, maze: False))
    monkeypatch.setattr(MazeEvents, "Dismiss", classmethod(Dismiss))
    monkeypatch.setattr(MazeNavigation, "maze", False)
    MazeNearMatch.Reset()
    return state


def Poll(screen, pattern, duration):
    """Shows a board for a while, polled every 500 ms. Returns the last grid."""
    screen["pattern"] = pattern
    grid = False
    for _ in range(duration // 500):
        grid = MazeNavigation.ClassifyScreen("", False)[0]
        screen["now"] += 500
    return grid


def test_FloorsAreTooDifferentForOneMisreadToMixThemUp():
    for left, right in combinations(FLOORS, 2):
        seen = "".join(MazeIdentifier.Observable(tile) for tile in left.pattern)
        assert MazeIdentifier.Mismatches(right.pattern, seen) > (2 * MazeIdentifier.NEAR_MISMATCHES)


def test_MisreadStartBoardIsDismissedFirstAndThenAccepted(screen):
    assert not Poll(screen, START_HIDDEN_LED, 1000)
    assert screen["dismissed"] == 2
    assert Poll(screen, START_HIDDEN_LED, 3000)
    assert MazeIdentifier.ResolveNear(False, START_HIDDEN_LED) is Maze.FLOOR_1_C


def test_FalsePlayerDotsAreNeverAcceptedButKeepTheWaitGoing(screen):
    assert not Poll(screen, START_FALSE_DOTS, 5000)
    assert Poll(screen, START_HIDDEN_LED, 500)


def test_FalseLedBeforeTheBossIsAccepted(screen, monkeypatch):
    monkeypatch.setattr(MazeNavigation, "maze", Maze.FLOOR_2_A)
    grid = Poll(screen, BEFORE_BOSS_FALSE_LED, 4000)
    assert MazeBoard.FindPlayer(grid) == [4, 1]


def test_RewardScreenIsNeverAccepted(screen, monkeypatch):
    monkeypatch.setattr(MazeNavigation, "maze", Maze.FLOOR_1_C)
    assert not Poll(screen, REWARD_SCREEN, 10000)
    assert screen["dismissed"] == 20


def test_WaitStartsOverAfterAnotherScreen(screen):
    Poll(screen, START_HIDDEN_LED, 2000)
    Poll(screen, REWARD_SCREEN, 500)
    assert not Poll(screen, START_HIDDEN_LED, 2000)
