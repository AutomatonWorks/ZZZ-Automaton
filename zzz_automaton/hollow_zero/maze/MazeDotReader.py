import re

from automaton_commons.libs.Ocr import OCR
from automaton_commons.pathfinding.vision.Framing import Framing
from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.screen.capture.LibScreen import (
    AspectRatio,
    GetGameCenter,
    GetGameClientOrigin,
    GetGameClientSize,
    Position,
    Resolution,
)
from automaton_commons.screen.markers.RingMarker import RingMarker
from automaton_commons.types.PixelDef import PixelDef
from yorha import TickCount
from zzz_automaton.screen.Offset import Offset

# =====================================================
# Reads the blinking dot of a combat stage: its icon and the distance label ("16.0m") next to it.
# The dot blinks, so the label is read with OCR and the icon only searched near it.
# MazeCombat is imported inside ReadDot: maze_combat.py imports this module (AHK #Include cycle).
# =====================================================

class MazeDotReader:
    # The box the dot marker never leaves: out of view it is pinned to its edge with a < or > arrow, behind the camera to its bottom.
    DISTANCE_AREA = PixelDef("", Position.C, AspectRatio.U, "MazeCombat.DISTANCE_AREA", {
        Resolution.FHD: [426, 137, 2131, 947, Offset.NONE], Resolution.WUXGA: [426, 150, 2131, 1035, Offset.NONE],
        Resolution.QHD: [581, 182, 2854, 1262, Offset.NONE], Resolution.WQXGA: [581, 200, 2854, 1380, Offset.NONE]
    })

    # The dot icon: a light grey disc inside a near black ring, breathing between these disc radii (QHD pixels).
    # Fitted on 8 screenshots: found in all with variation 35-50 and no false hit, false hits start at 60.
    MARKER_RADII_QHD = [10, 12, 14, 16]
    MARKER_BRIGHT = 0xDCDCDC
    MARKER_DARK = 0x1E1E1E
    MARKER_VARIATION = 45

    OCR_LOG_CHARS = 120
    # The marker breathes and blinks, so a single OCR miss says nothing: retry before giving up on a read.
    OCR_ATTEMPTS = 2

    lastOcrText = ""
    builtMarker = False
    lastIcon = False
    lastDotCheck = 0

    DOT_CHECK_MS = 500

    # The distance label only exists in the 3D scene. OCR is slow, so it is not read on every poll.
    @classmethod
    def IsDotVisible(cls):
        if (TickCount() - cls.lastDotCheck) < cls.DOT_CHECK_MS:
            return False
        cls.lastDotCheck = TickCount()
        return bool(cls.ReadDistance())

    # Returns {distance, x, y, w, text} of the "16.0m" label (x is the label's center, client coordinates), or False.
    # OCR reads it with noise around it ("416.0m", "h16.om").
    @classmethod
    def ReadDistance(cls):
        for _ in range(cls.OCR_ATTEMPTS):
            label = cls.ParseLabel(LibOCR.FromArea(cls.DISTANCE_AREA))
            if label:
                return label
        return False

    @classmethod
    def ParseLabel(cls, result):
        if not result:
            cls.lastOcrText = "(nothing)"
            return False
        for word in result.words:
            found = re.search(r"(\d{1,2})[.,]([0-9o])\s*m", word.text, re.IGNORECASE)
            if found:
                rect = word.boundingRect
                origin = GetGameClientOrigin()
                return {
                    "distance": float(found[1] + "." + found[2].lower().replace("o", "0")),
                    "x": rect.x + (rect.w // 2) - origin[0],
                    "y": rect.y + (rect.h // 2) - origin[1],
                    "w": rect.w,
                    "text": word.text
                }
        cls.lastOcrText = "'" + result.text.replace("\n", " | ")[:cls.OCR_LOG_CHARS] + "'"
        return False

    @classmethod
    def Marker(cls):
        if not cls.builtMarker:
            scale = 1 / Framing.Of(GetGameClientSize()[1]).scale
            radii = []
            for radius in cls.MARKER_RADII_QHD:
                radii.append(_Round(radius * scale))
            cls.builtMarker = RingMarker("ZZZ_HZDot", radii, cls.MARKER_BRIGHT, cls.MARKER_DARK, cls.MARKER_VARIATION)
        return cls.builtMarker

    # The dot found by its icon, with the distance read from the label next to it; the label alone when the icon is not found.
    # Returns {x, y, distance, text, source, ms} with x, y the icon center (client) and distance 0 when the label was not read.
    # Searching the icon over the whole box takes seconds, so it is only ever searched in a window: around the last icon, or
    # around the label found by OCR of the whole box (a few hundred ms) when the icon moved away from it.
    @classmethod
    def ReadDot(cls):
        from zzz_automaton.hollow_zero.MazeCombat import MazeCombat
        start = TickCount()
        stop = MazeCombat.BannerSeen
        marker = cls.Marker()
        last = cls.lastIcon
        icon = False
        label = False
        if last:
            reach = Offset.COMBAT_TRACK_REACH.Get()
            icon = cls.FindInBox(marker, last["x"] - reach, last["y"] - reach, last["x"] + reach, last["y"] + reach, last["radius"], stop)
        if (not icon) and (not MazeCombat.fightStarted):
            label = cls.ReadDistance()
            if label:
                reach = Offset.COMBAT_LABEL_REACH.Get()
                icon = cls.FindInBox(marker, label["x"] - reach, label["y"] - Offset.COMBAT_LABEL_DROP.Get(), label["x"] + reach,
                                       label["y"] + Offset.COMBAT_LABEL_RISE.Get(), last["radius"] if last else 0, stop)
        cls.lastIcon = icon
        searchMs = TickCount() - start

        if icon:
            if not label:
                reach = Offset.COMBAT_LABEL_REACH.Get()
                rise = Offset.COMBAT_LABEL_RISE.Get()
                origin = GetGameClientOrigin()
                label = cls.ParseLabel(OCR.FromRect(origin[0] + icon["x"] - reach, origin[1] + icon["y"] - rise, reach * 2,
                                                      rise + Offset.COMBAT_LABEL_DROP.Get(), {"lang": "en-us"}))
            return {
                "x": icon["x"],
                "y": icon["y"],
                "distance": label["distance"] if label else 0,
                "text": label["text"] if label else "OCR " + cls.lastOcrText,
                "source": f"icon r{icon['radius']}",
                "ms": f"{searchMs}+{TickCount() - start - searchMs}"
            }
        if not label:
            return False
        side = -1 if (label["x"] < GetGameCenter()[0]) else 1
        return {
            "x": label["x"] + (side * Offset.COMBAT_DOT_OFFSET.Get()),
            "y": label["y"],
            "distance": label["distance"],
            "text": label["text"],
            "source": "label",
            "ms": searchMs
        }

    # The window clipped to the box where the dot can be.
    @classmethod
    def FindInBox(cls, marker, x1, y1, x2, y2, firstRadius, stop):
        box = cls.DISTANCE_AREA.Get()
        from_ = box.GetTopLeftCoords()
        to = box.GetBottomRightCoords()
        return marker.Find(max(x1, from_[0]), max(y1, from_[1]), min(x2, to[0]), min(y2, to[1]), firstRadius, stop)


def _Round(value: float) -> int:
    """AHK Round: halves go away from zero."""
    return int(value + 0.5) if (value >= 0) else -int(-value + 0.5)
