"""HZBoardShotTest.ahk2: the TV board reader on a 3440x1440 picture of the board, without the game.

The synthetic boards light the LEDs where .tools/hz_geometry placed them (data/hz_rects.json, fitted offline on real
captures), so they check the reader's rules and geometry on any machine.
"""

import json
from pathlib import Path

import numpy as np
import pytest

from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
from zzz_automaton.Constants import MazeTile
from zzz_automaton.hollow_zero.maze.MazeBoard import MazeBoard
from zzz_automaton.hollow_zero.maze.MazeIdentifier import MazeIdentifier
from zzz_automaton.hollow_zero.maze.Mazes import Maze

WIDTH, HEIGHT = 3440, 1440
RECTS = json.loads((Path(__file__).parents[1] / "data" / "hz_rects.json").read_text(encoding="utf-8"))
# SKIP_ICON's QHD search area
ICON_AREA = [258, 58, 299, 80]
REST_START = [7, 5]
BEFORE_GATE = [4, 7]
# where the key of the gate's Open prompt shows on 16:9 and 16:10
PROMPT_KEY_TILE = [6, 7]
# rects.json and the reader both round half away from zero, so they agree to the pixel
RECT_TOLERANCE = 1

# the LED colors as they look on the TV, written out so a wrong constant in the reader fails
GREEN_LED = "2BF53F"
RED_LED = "F02A30"
WHITE_LED = "E0E0E0"

FLOORS = [Maze.FLOOR_1_A, Maze.FLOOR_1_B, Maze.FLOOR_1_C, Maze.FLOOR_2_A, Maze.FLOOR_2_B]


def Color(hexColor):
    value = int(hexColor, 16)
    return [value & 0xFF, (value >> 8) & 0xFF, (value >> 16) & 0xFF]


def Paint(pixels, rect, hexColor):
    """A 3x3 spot in the middle of the rect, so nothing spills into a neighbouring search area."""
    x = (rect[0] + rect[2]) // 2
    y = (rect[1] + rect[3]) // 2
    pixels[(y - 1):(y + 2), (x - 1):(x + 2), :3] = Color(hexColor)


def Entry(board, row, col):
    return next(entry for entry in RECTS[board] if (entry["row1"] == row) and (entry["col1"] == col))


def BlankScreen(icon=True):
    pixels = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
    if icon:
        pixels[ICON_AREA[1]:(ICON_AREA[3] + 1), ICON_AREA[0]:(ICON_AREA[2] + 1), :3] = Color("CACACA")
    return pixels


def BoardScreen(maze):
    """What the TV shows of a 5x5 maze: a lit LED per open tile, the white player dot, one LED per 2x2 block."""
    pixels = BlankScreen()
    for index, tile in enumerate(maze.pattern):
        row, col = (index // maze.colCount) + 1, (index % maze.colCount) + 1
        seen = MazeIdentifier.Observable(tile)
        if seen == MazeTile.OPEN:
            Paint(pixels, Entry("board", row, col)["led"], GREEN_LED)
        elif seen == MazeTile.PLAYER:
            Paint(pixels, Entry("board", row, col)["dot"], WHITE_LED)
        elif (seen == MazeTile.BLOCK) and IsBlockCorner(maze, row, col):
            Paint(pixels, Entry("board", row, col)["block_led"], RED_LED)
    return pixels


def IsBlockCorner(maze, row, col):
    """The bottom-right cell of a 2x2 block, the one its LED sits under."""
    return (row > 1) and (col > 1) and (maze.pattern[((row - 2) * maze.colCount) + (col - 2)] == MazeTile.BLOCK)


def RestScreen(dots, edges=True):
    pixels = BlankScreen()
    if edges:
        for row, col in MazeBoard.REST_EDGE_TILES:
            Paint(pixels, Entry("rest", row, col)["led"], GREEN_LED)
    for row, col in dots:
        Paint(pixels, Entry("rest", row, col)["dot"], WHITE_LED)
    return pixels


def ExpectedRead(maze):
    return "".join(MazeIdentifier.Observable(tile) for tile in maze.pattern)


def RegisteredStart(maze):
    index = maze.pattern.index(MazeTile.PLAYER)
    return [(index // maze.colCount) + 1, (index % maze.colCount) + 1]


def AssertReadsAs(maze):
    grid = MazeBoard.ReadBoard()
    assert grid, maze.name
    read = MazeBoard.GridToString(grid)
    assert MazeBoard.GridToString(MazeBoard.ReadBoard()) == read
    assert MazeIdentifier.Mismatches(maze.pattern, read) == 0, read
    assert MazeIdentifier.Identify(read, False) is maze
    assert read.count(MazeTile.PLAYER) == 1
    assert MazeBoard.FindPlayer(grid) == RegisteredStart(maze)


# ---- synthetic boards ---------------------------------------------------------

@pytest.mark.parametrize("maze", FLOORS, ids=lambda maze: maze.name)
def test_ReadBoardReadsEachFloor(gameScreen, maze):
    gameScreen(BoardScreen(maze))
    AssertReadsAs(maze)
    assert MazeBoard.GridToString(MazeBoard.ReadBoard()) == ExpectedRead(maze)


def test_ReadBoardNeedsTheSkipIcon(gameScreen):
    pixels = BoardScreen(Maze.FLOOR_1_A)
    pixels[ICON_AREA[1]:(ICON_AREA[3] + 1), ICON_AREA[0]:(ICON_AREA[2] + 1), :3] = 0
    gameScreen(pixels)
    assert MazeBoard.ReadBoard() is False


def test_ReadBoardNeedsThePlayerDot(gameScreen):
    pixels = BoardScreen(Maze.FLOOR_1_A)
    row, col = RegisteredStart(Maze.FLOOR_1_A)
    dot = Entry("board", row, col)["dot"]
    pixels[dot[1]:(dot[3] + 1), dot[0]:(dot[2] + 1), :3] = 0
    gameScreen(pixels)
    assert MazeBoard.ReadBoard() is False


def test_RestAreaFindsTheSinglePlayerOnItsStart(gameScreen):
    gameScreen(RestScreen([REST_START]))
    grid = MazeBoard.ReadRestAreaBoard(Maze.REST_AREA)
    assert grid
    assert MazeBoard.FindPlayer(grid) == REST_START
    assert MazeBoard.GridToString(MazeBoard.ReadRestAreaBoard(Maze.REST_AREA)) == MazeBoard.GridToString(grid)


def test_RestAreaNeedsItsEdgeTilesLit(gameScreen):
    gameScreen(RestScreen([REST_START], edges=False))
    assert MazeBoard.ReadRestAreaBoard(Maze.REST_AREA) is False


def test_RestAreaRejectsTwoPlayerDots(gameScreen):
    gameScreen(RestScreen([REST_START, [3, 3]]))
    assert MazeBoard.ReadRestAreaBoard(Maze.REST_AREA) is False


def test_RestAreaIgnoresThePromptKeyWhenThePlayerIsElsewhere(gameScreen):
    gameScreen(RestScreen([BEFORE_GATE, PROMPT_KEY_TILE]))
    grid = MazeBoard.ReadRestAreaBoard(Maze.REST_AREA)
    assert grid
    assert MazeBoard.FindPlayer(grid) == BEFORE_GATE
    assert MazeBoard.GridToString(grid).count(MazeTile.PLAYER) == 1


def test_RestAreaFindsThePlayerOnThePromptKeyTile(gameScreen):
    gameScreen(RestScreen([PROMPT_KEY_TILE]))
    assert MazeBoard.FindPlayer(MazeBoard.ReadRestAreaBoard(Maze.REST_AREA)) == PROMPT_KEY_TILE


@pytest.mark.parametrize("read", [MazeBoard.ReadBoard, lambda: MazeBoard.ReadRestAreaBoard(Maze.REST_AREA)],
                         ids=["board", "rest area"])
def test_TheTilesAreReadFromOneCapture(gameScreen, monkeypatch, read):
    gameScreen(RestScreen([REST_START]))
    monkeypatch.setattr(type(MazeBoard.SKIP_ICON), "Wait", lambda *args, **kwargs: True)
    captures = []
    capture = ScreenSnapshot._Capture
    monkeypatch.setattr(ScreenSnapshot, "_Capture", classmethod(lambda cls, *area: captures.append(area) or capture(*area)))
    read()
    assert len(captures) == 1
    assert not ScreenSnapshot.IsActive()


# ---- geometry -----------------------------------------------------------------

def ReaderRects(geometry, entry):
    row, col = entry["row1"], entry["col1"]
    rects = {"led": MazeBoard.LedRect(geometry, row, col), "dot": MazeBoard.DotRect(geometry, row, col)}
    if "block_led" in entry:
        rects["block_led"] = MazeBoard.BlockLedRect(geometry, row, col)
    return rects


@pytest.mark.parametrize(("name", "board"), [("board", MazeBoard.BOARD), ("rest", MazeBoard.REST)])
def test_GeometryMatchesTheOfflineFit(gameScreen, name, board):
    gameScreen(BlankScreen())
    geometry = MazeBoard.Resolve(board)
    differences = []
    for entry in RECTS[name]:
        for kind, actual in ReaderRects(geometry, entry).items():
            if any(abs(actual[i] - entry[kind][i]) > RECT_TOLERANCE for i in range(4)):
                differences.append((entry["row1"], entry["col1"], kind, actual, entry[kind]))
    assert differences == []

