import struct

import pytest

from automaton_commons.screen.RingMarker import RingMarker
from automaton_commons.utils.Logger import Logger
from zzz_automaton.Constants import MazeTile
from zzz_automaton.hollow_zero.MazeIdentifier import MazeIdentifier
from zzz_automaton.hollow_zero.MazeNavigation import MazeNavigation
from zzz_automaton.hollow_zero.MazePlanner import MazePlanner
from zzz_automaton.hollow_zero.MazeTravel import MazeTravel
from zzz_automaton.hollow_zero.Mazes import Maze
from zzz_automaton.types.MazeDef import MazeDef


@pytest.fixture(autouse=True)
def quiet(monkeypatch):
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))


def BoardOf(maze):
    """What the screen shows of a registered maze: lit tiles, the player and blocks, no tile types."""
    return "".join(MazeIdentifier.Observable(tile) for tile in maze.pattern)


def test_MazeDefFindsGoalAndRewardsOneBased():
    maze = MazeDef("Test", ["R.F", "OPO"])
    assert (maze.rowCount, maze.colCount) == (2, 3)
    assert (maze.goalRow, maze.goalCol) == (1, 3)
    assert maze.rewards == [[1, 1]]


def test_MazeDefRejectsRaggedRowsAndMissingGoal():
    with pytest.raises(RuntimeError):
        MazeDef("Ragged", ["OOF", "OO"])
    with pytest.raises(RuntimeError):
        MazeDef("No goal", ["OOO"])


@pytest.mark.parametrize("maze", [maze for maze in Maze.All() if maze is not Maze.REST_AREA], ids=lambda maze: maze.name)
def test_EachRegisteredFloorIsIdentifiedFromItsBoard(maze):
    assert MazeIdentifier.Identify(BoardOf(maze)) is maze


def test_ResolveKeepsTheCachedMazeWhileItStillMatches():
    pattern = BoardOf(Maze.FLOOR_1_A)
    assert MazeIdentifier.Resolve(Maze.FLOOR_1_A, pattern) is Maze.FLOOR_1_A
    assert MazeIdentifier.Resolve(Maze.REST_AREA, pattern) is Maze.FLOOR_1_A


def test_PlannerGoesAroundAnEnemyWhenADetourExists():
    grid = [list("POO"),
            list("EWO"),
            list("FOO")]
    keys = MazePlanner.PlanKeys(grid, [1, 1], 3, 1)
    assert MazePlanner.JoinKeys(keys) == "ddssaa"


def test_PlannerReturnsFalseWithoutAPath():
    grid = [list("PWF")]
    assert MazePlanner.PlanKeys(grid, [1, 1], 1, 3) is False


def test_TravelTargetIsTheFarthestTileWithAClearRun(monkeypatch):
    maze = MazeDef("Line", ["POOVF"])
    monkeypatch.setattr(MazeNavigation, "maze", maze)
    monkeypatch.setattr(MazeNavigation, "visitedTiles", {})
    monkeypatch.setattr(MazeNavigation, "openedGates", {})
    monkeypatch.setattr(MazeNavigation, "collected", {})
    assert MazeTravel.TravelTarget([1, 1], ["d", "d", "d", "d"]) == [1, 4]


def test_RingMarkerTemplateIsA24BitBmpWithItsCenter(tmp_path):
    path = tmp_path / "marker.bmp"
    half = RingMarker.WriteTemplate(str(path), 10, 0xDCDCDC, 0x1E1E1E, 1.4)
    data = path.read_bytes()
    size = (half * 2) + 1
    assert data[:2] == b"BM"
    assert struct.unpack_from("<iiHH", data, 18) == (size, size, 1, 24)
    rowBytes = ((size * 3) + 3) & ~3
    center = 54 + ((size - 1 - half) * rowBytes) + (half * 3)
    assert tuple(data[center:center + 3]) == (0xDC, 0xDC, 0xDC)
    corner = 54 + ((size - 1) * rowBytes)
    assert tuple(data[corner:corner + 3]) == (0xFF, 0x00, 0xFF)


def test_MazeTileAlphabetIsWhatTheRegistryUses():
    used = set("".join(maze.pattern for maze in Maze.All()))
    alphabet = {value for name, value in vars(MazeTile).items() if not name.startswith("_")}
    assert used <= alphabet
