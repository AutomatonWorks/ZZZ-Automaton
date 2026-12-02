"""Which key sets would show their hints on each screenshot: every set Main registers, checked with its real
markers against a capture standing in for the game window.

    python tools/keyhint_audit.py [folder]

The folder defaults to the 3440x1440 keyhint captures. Each capture's expected sets come from EXPECTED; a set
that matches without being listed, or is listed and does not match, is reported as a mismatch.
"""

from __future__ import annotations

import os
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import numpy as np
from PIL import Image

import zzz_automaton  # noqa: F401
from automaton_commons.libs import Ocr as OcrModule
from automaton_commons.screen import LibScreen
from automaton_commons.screen.PixelReadMemo import PixelReadMemo
from automaton_commons.screen.ScreenKeys import ScreenKeys
from automaton_commons.screen.ScreenSnapshot import Frame, ScreenSnapshot
from automaton_commons.utils.FileHelper import FileHelper
from automaton_commons.utils.Logger import Logger
from zzz_automaton.Main import AssignHosts, RegisterScreenKeys

DEFAULT_FOLDER = r"E:\Code\#Automatons\AutomatonScreenshots\zzz\3440x1440\keyhints"

BAG = {"Bag", "Bag categories"}
BAG_VIEW = BAG | {"Bag view"}
AGENT = {"Agent switch", "Agent tabs"}
COMPENDIUM = {"Compendium tabs", "Compendium list"}

# Capture file name prefix -> the key sets that belong on it. Captures not listed expect none.
EXPECTED = {
    "bag_drive_disc": BAG_VIEW,
    "bag_wengine": BAG_VIEW,
    "bag_keyitems": BAG,
    "bag_materials": BAG,
    "character_screen": {"Agent list"},
    "compendium-errands": {"Compendium tabs"},
    "compendium-": COMPENDIUM,
    "disc_screen": {"Drive Discs", "Disc actions"},
    "wengine_screen": {"W-Engines", "W-Engine actions"},
    "equipment_screen": AGENT | {"Equipment disc slots"},
}


class CaptureScreen:
    """Stands in for the game window: every capture is cut from one screenshot."""

    def __init__(self) -> None:
        self.pixels = np.zeros((1, 1, 4), dtype=np.uint8)

    def Load(self, path: Path) -> None:
        rgb = np.asarray(Image.open(path).convert("RGB"))
        self.pixels = np.zeros((rgb.shape[0], rgb.shape[1], 4), dtype=np.uint8)
        self.pixels[:, :, :3] = rgb[:, :, ::-1]

    def Size(self) -> tuple[int, int]:
        return self.pixels.shape[1], self.pixels.shape[0]

    def Capture(self, x1, y1, x2, y2) -> Frame:
        full = Frame(1, self.pixels)
        clipped = full.Clip(x1, y1, x2, y2)
        if clipped is None:
            return Frame(1, np.zeros((0, 0, 4), dtype=np.uint8), max(int(x1), 0), max(int(y1), 0))
        return Frame(1, full.Area(*clipped).copy(), clipped[0], clipped[1])


def InstallScreen(screen: CaptureScreen) -> None:
    ScreenSnapshot._Capture = classmethod(lambda cls, *area: screen.Capture(*area))
    LibScreen._GameWinTitle = lambda: "capture"
    LibScreen.WinGetClientPos = lambda title: (0, 0, *screen.Size())
    # OCR measures its rect from the active window's client origin; the capture's origin is 0,0.
    OcrModule.WinExist = lambda title: 1
    OcrModule.ClientToScreen = lambda hwnd, x, y: (0, 0)
    OcrModule.KeepGameInFront = lambda: None
    Logger.Log = classmethod(lambda cls, message, level=None: None)
    # An empty data folder: default QoL keys and Dev mode off, whatever the developer's conf says.
    FileHelper.dataDir = tempfile.mkdtemp()
    AssignHosts()


def Expected(name: str) -> set[str]:
    for prefix, sets in EXPECTED.items():
        if name.startswith(prefix):
            return set(sets)
    return set()


def Matching() -> set[str]:
    with PixelReadMemo.Scope():
        return {screenSet.name for screenSet in ScreenKeys.sets if screenSet.IsOnScreen()}


def main() -> int:
    folder = Path(sys.argv[1]) if (len(sys.argv) > 1) else Path(DEFAULT_FOLDER)
    screen = CaptureScreen()
    InstallScreen(screen)
    RegisterScreenKeys()
    mismatches = 0
    for path in sorted(folder.glob("*.png")):
        screen.Load(path)
        found = Matching()
        expected = Expected(path.name)
        extra = sorted(found - expected)
        missing = sorted(expected - found)
        status = "ok  " if ((not extra) and (not missing)) else "FAIL"
        if status == "FAIL":
            mismatches += 1
        print(f"{status} {path.name[:60]}")
        print(f"       matched: {sorted(found)}")
        if extra:
            print(f"       extra:   {extra}")
        if missing:
            print(f"       missing: {missing}")
    print(f"\n{mismatches} capture(s) with a mismatch")
    return 1 if (mismatches > 0) else 0


if __name__ == "__main__":
    sys.exit(main())
