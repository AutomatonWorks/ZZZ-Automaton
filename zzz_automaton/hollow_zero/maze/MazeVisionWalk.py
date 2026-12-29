import math
import threading
import traceback
from dataclasses import replace
from pathlib import Path

import numpy as np

from automaton_commons.LibCommon import MoveCamByDegree, MoveCameraY
from automaton_commons.pathfinding.vision.CameraRig import CameraRig
from automaton_commons.pathfinding.vision.DepthModel import DepthModel
from automaton_commons.pathfinding.vision.Framing import Framing
from automaton_commons.pathfinding.vision.MarkerReader import MarkerReader
from automaton_commons.pathfinding.VisionPack import VisionPack
from automaton_commons.pathfinding.walk.VisionWalker import VisionWalker
from automaton_commons.screen.capture.LibScreen import GetGameClientSize
from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
from automaton_commons.screen.input.GameInput import Send
from automaton_commons.screen.window.GameWake import GameWake
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import Sleep, TickCount
from zzz_automaton.hollow_zero.maze.MazeDotReader import MazeDotReader

# Measured at 3440x1440 on the second boss's arena
RIG = CameraRig(fov=math.radians(50), pitch=math.radians(42), freshPitch=math.radians(46), boom=3.2, pivot=1.08,
                farHeight=3.1, ovalSquash=1.431, ovalOffset=0.92, hudTopLeft=(0.6211, 0.23),
                hudBottomRight=(0.504, 0.2823))
# The icon's oval is rounder on narrower screens: width over height of the screen, and of the oval, on 16:10 and 21:9
OVAL_SCREENS, OVAL_SHAPES = (2560 / 1600, 3440 / 1440), (1.118, RIG.ovalSquash)
# MoveCamByDegree turns this much more than asked
TURN_SCALE = 1.197
LABEL_GLYPHS = Path(__file__).resolve().parents[2] / ".img" / "hz_label_glyphs.npz"
# Room for the icon around the box its centre stays in, in pixels of the cut picture
ICON_ROOM = 36
# Characters break into a sprint after 1 or 2 seconds of running: the keys are let go for a moment before that
SPURT_MS = 1500
SPURT_GAP_MS = 60
# Share of the banner's area that is its red when it shows
BANNER_SHARE = 0.012


class _Host:
    def __init__(self, banner, bannerVariation) -> None:
        self._held = ""
        self._runningSince = 0
        area = banner.Get()
        color = int(area.color, 0)
        self._red = np.array([color & 0xFF, (color >> 8) & 0xFF, (color >> 16) & 0xFF])
        self._variation = bannerVariation
        self._x1, self._y1 = area.GetTopLeftCoords()
        self._x2, self._y2 = area.GetBottomRightCoords()

    def Grab(self) -> np.ndarray:
        width, height = GetGameClientSize()
        return ScreenSnapshot.LiveArea(0, 0, width - 1, height - 1).pixels[:, :, :3]

    def Arrived(self, picture: np.ndarray) -> bool:
        area = picture[self._y1:self._y2, self._x1:self._x2].astype(int)
        return bool((np.abs(area - self._red) < self._variation).all(-1).mean() > BANNER_SHARE)

    def Turn(self, degrees: float) -> None:
        MoveCamByDegree(degrees / TURN_SCALE)

    def Tilt(self, pixels: int) -> None:
        MoveCameraY(-pixels)

    def Hold(self, keys: str) -> None:
        if self._held and keys and ((TickCount() - self._runningSince) >= SPURT_MS):
            self._Press("")
            Sleep(SPURT_GAP_MS)
        if not self._held:
            self._runningSince = TickCount()
        self._Press(keys)

    def _Press(self, keys: str) -> None:
        for key in self._held:
            if key not in keys:
                Send("{" + key + " up}")
        for key in keys:
            if key not in self._held:
                Send("{" + key + " down}")
        self._held = keys

    def Wake(self) -> None:
        GameWake.Wake()


class MazeVisionWalk:
    """Reaches the enemies of an arena with walls in the way, whatever the character's height and speed."""

    TIMEOUT_S = 40

    _model: DepthModel | None = None
    _loader: threading.Thread | None = None

    # Starts on its own thread: the first time it is a long download.
    @classmethod
    def Prepare(cls):
        if cls._model or (cls._loader and cls._loader.is_alive()):
            return
        cls._loader = threading.Thread(target=cls.Load, name="vision-pack", daemon=True)
        cls._loader.start()

    @classmethod
    def Load(cls):
        try:
            VisionPack.Ensure()
            width, height = GetGameClientSize()
            cls._model = DepthModel(VisionPack.ModelPath(), Framing.Of(height).Aspect(width, height))
            Logger.Log("Vision walk: ready", LogLevel.DEBUG)
        except Exception as error:
            Logger.Log(f"Vision walk not available: {error}", LogLevel.ERROR)

    @classmethod
    def IsReady(cls):
        return cls._model is not None

    @classmethod
    def Release(cls):
        cls._model = None

    # True once the threat banner shows.
    @classmethod
    def Walk(cls, banner, bannerVariation):
        try:
            walker = VisionWalker(_Host(banner, bannerVariation), MarkerReader(LABEL_GLYPHS, cls._IconArea()),
                                  cls._model, cls._Rig())
            return walker.Walk(cls.TIMEOUT_S)
        except Exception as error:
            Logger.Log(f"Vision walk failed: {error}", LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            return False

    @staticmethod
    def _Rig() -> CameraRig:
        width, height = GetGameClientSize()
        return replace(RIG, ovalSquash=float(np.interp(width / height, OVAL_SCREENS, OVAL_SHAPES)))

    @staticmethod
    def _IconArea():
        framing = Framing.Of(GetGameClientSize()[1])
        box = MazeDotReader.DISTANCE_AREA.Get()
        left, top = framing.Point(*box.GetTopLeftCoords())
        right, bottom = framing.Point(*box.GetBottomRightCoords())
        return (left - ICON_ROOM, top - ICON_ROOM, right + ICON_ROOM, bottom + ICON_ROOM)
