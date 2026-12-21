import ctypes
import os
import platform

from automaton_commons.screen.capture.LibScreen import (
    GetGameClientOrigin,
    GetGameClientSize,
    IsUltrawide,
    _GameWinTitle,
)
from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.storage.FileHelper import FileHelper
from yorha import (
    ANow,
    CoordModePixel,
    FormatTime,
    MonitorGet,
    MonitorGetCount,
    MonitorGetPrimary,
    ScreenHeight,
    ScreenWidth,
    WinActive,
    WinGetClientPos,
    WinGetPos,
)
from zzz_automaton.hollow_zero.maze.MazeBoard import MazeBoard
from zzz_automaton.hollow_zero.maze.MazePlayback import MazePlayback
from zzz_automaton.hollow_zero.maze.Mazes import Maze

LOGPIXELSX = 88
BMP_FILE_HEADER_SIZE = 14
BMP_INFO_HEADER_SIZE = 40


# Records what the bot sees live to compare it with a normal screenshot. Run it with the board on screen.
# Writes report.txt and capture.bmp to the diagnostics folder.
class HZBoardDiagnostic:

    @classmethod
    def Run(cls):
        folder = os.path.join(FileHelper.dataDir, "diagnostics", "hz_board_" + FormatTime(ANow(), "yyyyMMdd_HHmmss"))
        os.makedirs(folder, exist_ok=True)
        reportPath = os.path.join(folder, "report.txt")
        Logger.Log("HZ board diagnostic started: " + folder, LogLevel.INFO)

        title  = _GameWinTitle()
        size   = GetGameClientSize()
        origin = GetGameClientOrigin()
        if title == "":
            Logger.Log(f"HZ board diagnostic: the game was not found, using the {size[0]}x{size[1]} fallback client size.", LogLevel.WARN)

        env = "== Environment ==\n"
        env += f"Screen: {ScreenWidth()}x{ScreenHeight()}\n"
        env += f"A_ScreenDPI: {cls.DiagQuery(cls.DiagScreenDpi)}\n"
        env += f"GetDpiForSystem: {cls.DiagQuery(lambda: ctypes.windll.user32.GetDpiForSystem())}\n"
        env += f"IsProcessDPIAware: {cls.DiagQuery(lambda: ctypes.windll.user32.IsProcessDPIAware())}\n"
        env += f"GetProcessDpiAwareness: {cls.DiagQuery(cls.DiagDpiAwareness)}\n"
        env += f"A_OSVersion: {platform.version()}\n"
        env += f"A_CoordModePixel: {CoordModePixel()}\n"
        env += f"Monitors: {cls.DiagQuery(MonitorGetCount)} (primary {cls.DiagQuery(MonitorGetPrimary)})\n"
        monitorCount = cls.DiagQuery(MonitorGetCount)
        for index in range(1, (monitorCount if isinstance(monitorCount, int) else 0) + 1):
            env += f"  Monitor {index}: {cls.DiagQuery(lambda index=index: cls.DiagMonitor(index))}\n"
        env += "Game window title: " + ("(none)" if (title == "") else title) + "\n"
        env += f"GetGameClientSize: {size[0]}x{size[1]}\n"
        env += f"GetGameClientOrigin: {origin[0]},{origin[1]}\n"
        env += f"IsUltrawide: {cls.DiagQuery(IsUltrawide)}\n"
        env += f"WinGetPos (x y w h): {cls.DiagQuery(lambda: cls.DiagWindowRect(title, False))}\n"
        env += f"WinGetClientPos (x y w h): {cls.DiagQuery(lambda: cls.DiagWindowRect(title, True))}\n"
        env += "Game window active: " + cls.DiagQuery(lambda: "yes" if ((title != "") and WinActive(title)) else "no") + "\n"
        env += f"Game PID: {cls.DiagQuery(FileHelper.GetGamePID)}\n"
        env += f"Capture: capture.bmp is the client area, origin {origin[0]},{origin[1]} size {size[0]}x{size[1]}\n\n"
        cls.AppendToReport(reportPath, env)

        skipIcon = cls.DiagQuery(lambda: "true" if MazeBoard.SKIP_ICON.Wait(25, MazeBoard.ICON_VARIATION, False) else "false")
        skipIconAccelerated = cls.DiagQuery(lambda: "true" if MazePlayback.SKIP_ICON_ACCELERATED.Wait(
            25, MazePlayback.ACCELERATED_VARIATION, False) else "false")
        screen = "== Screen state ==\n"
        screen += f"SKIP_ICON: {skipIcon}\n"
        screen += f"SKIP_ICON_ACCELERATED: {skipIconAccelerated}\n\n"
        cls.AppendToReport(reportPath, screen)

        board = cls.DiagResolve(MazeBoard.BOARD)
        rest  = cls.DiagResolve(MazeBoard.REST)
        cls.AppendToReport(reportPath, "== Rectangles x1 y1 x2 y2 (led/dot/block), live results ==\n")
        cls.AppendToReport(reportPath, cls.DiagTiles("BOARD 5x5", board, 5, 5, True))
        cls.AppendToReport(reportPath, cls.DiagTiles("REST 7x9", rest, 7, 9, False))

        reads = "== Reader results ==\n"
        reads += f"ReadBoard: {cls.DiagQuery(lambda: cls.DiagGrid(MazeBoard.ReadBoard()))}\n"
        reads += f"ReadRestAreaBoard: {cls.DiagQuery(lambda: cls.DiagGrid(MazeBoard.ReadRestAreaBoard(Maze.REST_AREA)))}\n\n"
        cls.AppendToReport(reportPath, reads)

        captured = cls.CaptureScreenToBmp(os.path.join(folder, "capture.bmp"), 0, 0, size[0], size[1])
        cls.AppendToReport(reportPath, "== Capture ==\ncapture.bmp written: " + ("yes" if captured else "NO") + "\n")
        Logger.Log("HZ board diagnostic finished: " + folder, LogLevel.INFO)

    @staticmethod
    def AppendToReport(reportPath, text):
        with open(reportPath, "a", encoding="utf-8", newline="") as file:
            file.write(text)

    @staticmethod
    def DiagQuery(query):
        try:
            return query()
        except Exception as e:
            return f"ERROR {e}"

    @staticmethod
    def DiagScreenDpi():
        import win32gui
        import win32print

        screenDC = win32gui.GetDC(0)
        try:
            return win32print.GetDeviceCaps(screenDC, LOGPIXELSX)
        finally:
            win32gui.ReleaseDC(0, screenDC)

    @staticmethod
    def DiagDpiAwareness():
        awareness = ctypes.c_int(0)
        ctypes.windll.shcore.GetProcessDpiAwareness(None, ctypes.byref(awareness))
        return awareness.value

    @staticmethod
    def DiagMonitor(index):
        import win32api

        left, top, right, bottom = MonitorGet(index)
        handle = win32api.EnumDisplayMonitors()[index - 1][0]
        name = win32api.GetMonitorInfo(handle)["Device"]
        return f"{left},{top},{right},{bottom} ({right - left}x{bottom - top}) {name}"

    @staticmethod
    def DiagWindowRect(title, client):
        if title == "":
            return "no game window"
        if client:
            x, y, w, h = WinGetClientPos(title)
        else:
            x, y, w, h = WinGetPos(title)
        return f"{x} {y} {w} {h}"

    @staticmethod
    def DiagResolve(board):
        try:
            return MazeBoard.Resolve(board)
        except Exception:
            return False

    @staticmethod
    def DiagGrid(grid):
        return MazeBoard.GridToString(grid) if grid else "false"

    @staticmethod
    def DiagRect(rect):
        return f"{rect[0]} {rect[1]} {rect[2]} {rect[3]}"

    @classmethod
    def DiagTiles(cls, label, geometry, rowCount, colCount, withBlock):
        if not geometry:
            return label + ": geometry could not be resolved\n\n"
        text = f"{label} anchor {geometry['anchorX']},{geometry['anchorY']}\n"
        for row in range(1, rowCount + 1):
            for col in range(1, colCount + 1):
                ledRect = MazeBoard.LedRect(geometry, row, col)
                dotRect = MazeBoard.DotRect(geometry, row, col)
                hasLed = 1 if MazeBoard.HasLed(ledRect) else 0
                white = 1 if MazeBoard.RectHasColor(dotRect, MazeBoard.WHITE_LED, MazeBoard.WHITE_VARIATION) else 0
                text += f"{row},{col} led {cls.DiagRect(ledRect)} hasLed {hasLed} dot {cls.DiagRect(dotRect)} white {white}"
                if withBlock:
                    blockRect = MazeBoard.BlockLedRect(geometry, row, col)
                    hasBlockLed = 1 if MazeBoard.HasLed(blockRect) else 0
                    text += f" block {cls.DiagRect(blockRect)} hasBlockLed {hasBlockLed}"
                text += "\n"
        return text + "\n"

    # Every cluster of pixels near `color` inside rect [x1, y1, x2, y2], each as {n, cx, cy, x1, y1, x2, y2}.

    # 8-connected pixels near target around a hit, bounded to a 24x24 window. The hit itself always counts.
    # Pixels already in an earlier cluster stay with it, so a cluster cut by a rectangle border is not found twice.

    # Same GDI path as a normal screen read: BitBlt from the screen DC into a bottom-up 32 bit DIB, saved as .bmp.
    @staticmethod
    def CaptureScreenToBmp(path, x, y, width, height):
        try:
            frame = ScreenSnapshot.LiveArea(x, y, (x + width) - 1, (y + height) - 1)
        except OSError:
            return False
        if (frame.width == 0) or (frame.height == 0):
            return False
        bottomUp = frame.pixels[::-1].tobytes()
        imageSize = len(bottomUp)
        headersSize = BMP_FILE_HEADER_SIZE + BMP_INFO_HEADER_SIZE
        fileHeader = b"BM" + (headersSize + imageSize).to_bytes(4, "little") + bytes(4) + headersSize.to_bytes(4, "little")
        infoHeader = (BMP_INFO_HEADER_SIZE.to_bytes(4, "little") + frame.width.to_bytes(4, "little", signed=True)
                      + frame.height.to_bytes(4, "little", signed=True) + (1).to_bytes(2, "little") + (32).to_bytes(2, "little")
                      + bytes(4) + imageSize.to_bytes(4, "little") + bytes(16))
        with open(path, "wb") as file:
            file.write(fileHeader)
            file.write(infoHeader)
            file.write(bottomUp)
        return True
