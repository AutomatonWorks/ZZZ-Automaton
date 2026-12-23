import sys

import pytest

if sys.platform != "win32":
    pytest.skip("the screen capture is Windows-only", allow_module_level=True)

import numpy as np  # noqa: E402
from PySide6.QtGui import QImage  # noqa: E402

from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot  # noqa: E402
from yorha.vision.Capture import Frame  # noqa: E402
from zzz_automaton.battle.teams.Team import Agent  # noqa: E402
from zzz_automaton.utils.screen.ImageComparator import ImageComparator  # noqa: E402

SIZE = 8


class Area:
    def __init__(self, x1, y1, x2, y2) -> None:
        self._c1 = [x1, y1]
        self._c2 = [x2, y2]

    def GetTopLeftCoords(self):
        return self._c1

    def GetBottomRightCoords(self):
        return self._c2


def PortraitPixels() -> np.ndarray:
    """SIZE x SIZE x 3 (B, G, R): a gradient so every bin is not the same."""
    pixels = np.zeros((SIZE, SIZE, 3), dtype=np.uint8)
    for y in range(SIZE):
        for x in range(SIZE):
            pixels[y, x] = [x * 30, y * 30, (x + y) * 15]
    return pixels


@pytest.fixture
def screen(monkeypatch):
    framePixels = np.zeros((32, 32, 4), dtype=np.uint8)

    def Capture(cls, x1, y1, x2, y2) -> Frame:
        full = Frame(1, framePixels.copy())
        clipped = full.Clip(x1, y1, x2, y2)
        return Frame(1, full.Area(*clipped).copy(), clipped[0], clipped[1])

    monkeypatch.setattr(ScreenSnapshot, "_Capture", classmethod(Capture))
    monkeypatch.setattr(ImageComparator, "_portraitCache", {})
    monkeypatch.setattr(ImageComparator, "_portraitHistCache", {})
    return framePixels


@pytest.fixture
def imgDir(tmp_path):
    (tmp_path / "characters").mkdir()
    pixels = PortraitPixels()
    image = QImage(SIZE, SIZE, QImage.Format.Format_RGB32)
    for y in range(SIZE):
        for x in range(SIZE):
            blue, green, red = (int(value) for value in pixels[y, x])
            image.setPixel(x, y, 0xFF000000 | (red << 16) | (green << 8) | blue)
    assert image.save(str(tmp_path / "characters" / "Hero1.png"), "PNG")
    return tmp_path


def test_DetectsThePortraitOnScreen(screen, imgDir):
    screen[4:(4 + SIZE), 6:(6 + SIZE), :3] = PortraitPixels()
    found = ImageComparator.Detect(Agent("Hero", 1), Area(6, 4, 6 + SIZE, 4 + SIZE), 1080, str(imgDir))
    assert found == str(imgDir / "characters" / "Hero1.png")


def test_AnotherPictureIsNoMatch(screen, imgDir):
    screen[4:(4 + SIZE), 6:(6 + SIZE), :3] = 200
    assert ImageComparator.Detect(Agent("Hero", 1), Area(6, 4, 6 + SIZE, 4 + SIZE), 1080, str(imgDir)) is False


def test_AnAgentWithoutPortraitsIsNoMatch(screen, imgDir):
    assert ImageComparator.Detect(Agent("Nobody", 1), Area(6, 4, 6 + SIZE, 4 + SIZE), 1080, str(imgDir)) is False
