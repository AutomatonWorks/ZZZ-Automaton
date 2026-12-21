"""Run from the repo root: .venv/Scripts/python -m zzz_automaton.testing.HZBoardShotTest <folder with the floor*.png shots>"""

import json
import os
import sys
from pathlib import Path

import numpy as np

from automaton_commons.screen.capture import LibScreen
from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import LogLevel
from yorha import ANow, FormatTime
from yorha.vision.Capture import Frame, LoadImageBgr
from zzz_automaton.Constants import MazeTile
from zzz_automaton.hollow_zero.maze.MazeBoard import MazeBoard
from zzz_automaton.hollow_zero.maze.MazeIdentifier import MazeIdentifier
from zzz_automaton.hollow_zero.maze.Mazes import Maze

# Screenshots tester for HZ maze screenshots in docs\ that doesn't need a game running

SHOT_WIDTH = 3440
SHOT_HEIGHT = 1440
RECT_TOLERANCE = 1
RECTS_FILE = Path(__file__).resolve().parents[2] / "tests" / "data" / "hz_rects.json"

report: list[str] = []
checks: list[dict] = []
# The picture the reader takes for the game's client area, height x width x 4 (B, G, R, unused).
shown = {"pixels": np.zeros((SHOT_HEIGHT, SHOT_WIDTH, 4), dtype=np.uint8)}


def Main(args) -> int:
    from zzz_automaton.Main import AssignHosts

    AssignHosts()
    LoggerModule.LOG_LEVEL = LogLevel.ERROR
    Say("HZBoardShotTest " + FormatTime(ANow(), "yyyy-MM-dd HH:mm:ss"))
    if len(args) != 1:
        Say("FAIL: pass the folder that holds floor1a.png to floor2b.png and floorrest.png.")
        return Finish(1)

    try:
        RunChecks(args[0])
    except Exception as err:
        Say(f"FAIL: unexpected error: {err!r}")
        checks.append({"name": "run", "ok": False})

    failed = sum(1 for check in checks if not check["ok"])
    Say("")
    Say("RESULT: " + ("PASS" if (failed == 0) else "FAIL") + f" ({len(checks) - failed} of {len(checks)} checks passed)")
    return Finish(0 if (failed == 0) else 1)


def Finish(code) -> int:
    print("\n".join(report))
    return code


def Say(text):
    report.append(text)


def Pass(name, ok):
    checks.append({"name": name, "ok": ok})
    Say("  " + ("PASS" if ok else "FAIL") + ": " + name)


# =====================================================
# Window
# =====================================================

def RunChecks(shotsDir):
    UseShotsAsGameWindow()
    Say("Screenshots: " + shotsDir)
    Say("RECTS: " + ("rects.json found" if RECTS_FILE.exists() else "rects.json not found"))

    for shot in [
        {"file": "floor1a.png", "maze": Maze.FLOOR_1_A},
        {"file": "floor1b.png", "maze": Maze.FLOOR_1_B},
        {"file": "floor1c.png", "maze": Maze.FLOOR_1_C},
        {"file": "floor2a.png", "maze": Maze.FLOOR_2_A},
        {"file": "floor2b.png", "maze": Maze.FLOOR_2_B},
    ]:
        CheckMaze(shotsDir, shot)
    CheckRestArea(shotsDir)


# The reader reads the shown picture through the same pixel searches it runs on the game's client area.
def UseShotsAsGameWindow():
    def Capture(cls, x1, y1, x2, y2):
        full = Frame(1, shown["pixels"])
        clipped = full.Clip(x1, y1, x2, y2)
        if clipped is None:
            return Frame(1, full.pixels[:0, :0].copy(), max(int(x1), 0), max(int(y1), 0))
        return Frame(1, full.Area(*clipped).copy(), clipped[0], clipped[1])

    LibScreen._GameWinTitle = lambda: "ahk_pid 1"
    LibScreen.WinGetClientPos = lambda title: (0, 0, shown["pixels"].shape[1], shown["pixels"].shape[0])
    ScreenSnapshot._Capture = classmethod(Capture)


def ShowShot(shotsDir, file):
    path = os.path.join(shotsDir, file)
    if not os.path.exists(path):
        raise FileNotFoundError("Missing screenshot " + path)
    bgr = LoadImageBgr(path)
    pixels = np.zeros((bgr.shape[0], bgr.shape[1], 4), dtype=np.uint8)
    pixels[:, :, :3] = bgr
    shown["pixels"] = pixels


def DescribeView():
    size = LibScreen.GetGameClientSize()
    iconSeen = MazeBoard.SKIP_ICON.Wait(25, MazeBoard.ICON_VARIATION, False)
    Say(f"  GetGameClientSize: {size[0]}x{size[1]}")
    Say("  SKIP_ICON visible: " + ("yes" if iconSeen else "NO"))
    return (size[0] == SHOT_WIDTH) and (size[1] == SHOT_HEIGHT) and iconSeen


# =====================================================
# 5x5 mazes
# =====================================================

def CheckMaze(shotsDir, shot):
    maze = shot["maze"]
    Say("")
    Say(f"== {shot['file']} ({maze.name}) ==")
    try:
        ShowShot(shotsDir, shot["file"])
        viewOk = DescribeView()
        Pass("the app sees the shown window as the game and the skip icon", viewOk)

        grid = MazeBoard.ReadBoard()
        again = MazeBoard.ReadBoard()
        read = MazeBoard.GridToString(grid) if grid else ""
        readAgain = MazeBoard.GridToString(again) if again else ""

        expected = "".join(MazeIdentifier.Observable(tile) for tile in maze.pattern)
        mismatches = MazeIdentifier.Mismatches(maze.pattern, read) if grid else len(maze.pattern)
        identified = MazeIdentifier.Identify(read, False) if grid else False
        player = MazeBoard.FindPlayer(grid) if grid else False
        playerCount = read.count(MazeTile.PLAYER)
        playerIndex = maze.pattern.index(MazeTile.PLAYER)
        expectedPlayer = [(playerIndex // maze.colCount) + 1, (playerIndex % maze.colCount) + 1]
        onStart = bool(player) and (player == expectedPlayer)

        Say("  read:      " + (read if grid else "(no board)"))
        Say(f"  expected:  {expected}  (the player cell is ignored)")
        Say(f"  mismatches: {mismatches}")
        Say("  identified as: " + (identified.name if identified else "(nothing)"))
        Say("  player found: " + (FormatCell(player) if player else "(none)") + ", registered start " + FormatCell(expectedPlayer)
            + ("" if onStart else " (informational, differs)"))
        Say("  rows (read | expected):")
        for line in SideBySide(read, expected, maze.colCount):
            Say("    " + line)

        Pass("stable reading", read == readAgain)
        Pass("board read with 0 mismatches and identified as " + maze.name, bool(grid) and (mismatches == 0) and (identified is maze))
        Pass(f"exactly one player cell ({playerCount}), on the registered start", bool(grid) and (playerCount == 1) and onStart)
    except Exception as err:
        Say(f"  ERROR: {err}")
        Pass("no error while reading " + shot["file"], False)


def FormatCell(cell):
    return f"[row {cell[0]}, col {cell[1]}] 1-based"


def SideBySide(read, expected, cols):
    lines = []
    rows = len(expected) // cols
    for row in range(rows):
        start = row * cols
        left = "-----" if (read == "") else read[start:(start + cols)]
        lines.append(left + " | " + expected[start:(start + cols)])
    return lines


# =====================================================
# Rest area
# =====================================================

def CheckRestArea(shotsDir):
    Say("")
    Say("== floorrest.png (Rest area) ==")
    try:
        ShowShot(shotsDir, "floorrest.png")
        viewOk = DescribeView()
        Pass("the app sees the shown window as the game and the skip icon", viewOk)

        grid = MazeBoard.ReadRestAreaBoard(Maze.REST_AREA)
        again = MazeBoard.ReadRestAreaBoard(Maze.REST_AREA)
        read = MazeBoard.GridToString(grid) if grid else ""
        readAgain = MazeBoard.GridToString(again) if again else ""
        player = MazeBoard.FindPlayer(grid) if grid else False

        Say("  player found: " + (FormatCell(player) if player else "(none, the reader returned false)")
            + ", expected [row 7, col 5] 1-based")
        if grid:
            Say("  grid:")
            colCount = Maze.REST_AREA.colCount
            for row in range(len(grid)):
                Say("    " + read[(row * colCount):((row + 1) * colCount)])

        Pass("stable reading", read == readAgain)
        Pass("single player at the bottom-centre start tile", player == [7, 5])

        Say("")
        Say("== geometry against rects.json ==")
        CompareGeometry()
    except Exception as err:
        Say(f"  ERROR: {err}")
        Pass("no error while reading floorrest.png", False)


# =====================================================
# Geometry against tests\data\hz_rects.json
# =====================================================

# rects.json is {"board": [...], "rest": [...]}, one entry per tile with row1 and col1 (1-based), led, dot and, on the 5x5
# board, block_led. Every rect is compared with what the reader computes.
def CompareGeometry():
    if not RECTS_FILE.exists():
        Say("  rects.json not found, the geometry comparison is skipped.")
        return
    root = json.loads(RECTS_FILE.read_text(encoding="utf-8"))
    compared    = 0
    differences = 0
    for name, board in {"board": MazeBoard.BOARD, "rest": MazeBoard.REST}.items():
        geometry = MazeBoard.Resolve(board)
        for entry in root[name]:
            row   = entry["row1"]
            col   = entry["col1"]
            rects = {"led": MazeBoard.LedRect(geometry, row, col), "dot": MazeBoard.DotRect(geometry, row, col)}
            if "block_led" in entry:
                rects["block_led"] = MazeBoard.BlockLedRect(geometry, row, col)
            for kind, actual in rects.items():
                compared += 1
                if not SameRect(actual, entry[kind]):
                    differences += 1
                    Say(f"  {name} [{row},{col}] {kind}: reader {RectText(actual)}, rects.json {RectText(entry[kind])}")
    Say(f"  compared {compared} rects, {differences} differ by more than {RECT_TOLERANCE} px.")
    Pass(f"geometry matches rects.json within {RECT_TOLERANCE} px", (compared > 0) and (differences == 0))


def SameRect(left, right):
    return all(abs(left[index] - right[index]) <= RECT_TOLERANCE for index in range(4))


def RectText(rect):
    return f"[{rect[0]},{rect[1]},{rect[2]},{rect[3]}]"


if __name__ == "__main__":
    sys.exit(Main(sys.argv[1:]))
