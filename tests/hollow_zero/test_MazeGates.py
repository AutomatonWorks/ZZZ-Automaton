import pytest

from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
from zzz_automaton.hollow_zero.maze.MazePlanner import MazePlanner
from zzz_automaton.hollow_zero.maze.Mazes import Maze
from zzz_automaton.hollow_zero.maze.MazeTravel import MazeTravel

# Rest area tiles, 1-based
BEFORE_GATE = [4, 7]
GATE = [4, 8]
REWARD = [3, 9]
# As close to the reward as a closed gate lets the player get, behind a wall
NEXT_TO_REWARD = [3, 7]


@pytest.fixture
def restArea(monkeypatch):
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))
    monkeypatch.setattr(MazeNavigation, "maze", Maze.REST_AREA)
    monkeypatch.setattr(MazeNavigation, "visitedTiles", {})
    monkeypatch.setattr(MazeNavigation, "openedGates", {})
    monkeypatch.setattr(MazeNavigation, "collected", {})
    monkeypatch.setattr(MazeTravel, "travelFailures", 0)


def Index(tile):
    return MazePlanner.CellIndex(tile[0], tile[1], Maze.REST_AREA.colCount)


def Plan(player):
    grid = [list(Maze.REST_AREA.pattern[start:(start + 9)]) for start in range(0, 63, 9)]
    return MazePlanner.PlanKeys(grid, player, REWARD[0], REWARD[1], Maze.REST_AREA)


def test_GateThatWasOnlyPressedIsNotClickedThrough(restArea):
    MazeNavigation.openedGates[Index(GATE)] = True
    assert MazeTravel.TravelTarget(BEFORE_GATE, Plan(BEFORE_GATE)) is False


def test_GateThatWasCrossedIsClickedThrough(restArea):
    MazeNavigation.visitedTiles[Index(GATE)] = True
    assert MazeTravel.TravelTarget(BEFORE_GATE, Plan(BEFORE_GATE)) == REWARD


def test_RewardIsReachedWhenTheGateMissesItsFirstPress(restArea, monkeypatch):
    game = {"player": BEFORE_GATE, "gateOpen": False}

    def Travel(cls, player, target):
        reachable = (target != REWARD) or game["gateOpen"]
        landed = target if reachable else NEXT_TO_REWARD
        if target == GATE:
            landed = BEFORE_GATE
        moved = landed != player
        game["player"] = landed
        return moved

    def Step(cls, player, key):
        destination = MazePlanner.StepDestination(player, key)
        if destination == GATE:
            game["gateOpen"] = True
        game["player"] = destination
        return True

    def MissedPress(cls, player, key):
        destination = MazePlanner.StepDestination(player, key)
        if destination == GATE:
            MazeNavigation.openedGates[Index(GATE)] = True
    monkeypatch.setattr(MazeTravel, "Travel", classmethod(Travel))
    monkeypatch.setattr(MazeTravel, "OpenGateBefore", classmethod(MissedPress))
    monkeypatch.setattr(MazeNavigation, "Step", classmethod(Step))

    for _ in range(20):
        if game["player"] == REWARD:
            break
        MazeNavigation.visitedTiles[Index(game["player"])] = True
        MazeNavigation.MoveTowards(game["player"], Plan(game["player"]))
    assert game["player"] == REWARD
