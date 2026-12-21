import glob
import os

import numpy as np

from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.screen.ImageLoader import ImageLoader
from yorha.vision.Capture import LoadImageBgr

BINS = 16


class ImageComparator:

    # Histogram intersection score threshold (0-1). Higher = stricter.
    PORTRAIT_THRESHOLD = 0.90

    # Lazy cache: character.name -> [{path, w, h}, ...]
    _portraitCache = {}

    # Lazy cache: imgPath -> histogram (48 normalized floats)
    _portraitHistCache = {}

    # variation param kept for call-site compatibility; values >= 1 are old color-variation
    # numbers and are ignored - PORTRAIT_THRESHOLD is used instead.
    # Pass a float 0-1 to override the threshold for this call.
    @classmethod
    def Detect(cls, character, area, screenHeight, imgDir, variation=0, log=False):
        if character.name not in cls._portraitCache:
            entries = []
            for path in sorted(glob.glob(os.path.join(imgDir, "characters", character.name + "*.png"))):
                size = ImageLoader.GetSize(path)
                entries.append({"path": path, "w": size["width"], "h": size["height"]})
            cls._portraitCache[character.name] = entries

        c1 = area.GetTopLeftCoords()
        c2 = area.GetBottomRightCoords()
        t = variation if ((variation > 0) and (variation < 1)) else cls.PORTRAIT_THRESHOLD

        Logger.Log(f"ImageComparator [{character.name}] height={screenHeight} threshold={t}", LogLevel.VERYVERBOSE)

        areaW = c2[0] - c1[0]
        areaH = c2[1] - c1[1]
        scrHist = cls._ComputeScreenHistogram(c1[0], c1[1], areaW, areaH)

        for entry in cls._portraitCache[character.name]:
            tplHist = cls._GetHistogram(entry["path"])
            score = cls._HistIntersection(tplHist, scrHist)
            Logger.Log(f"ImageComparator [{entry['path']}] score={score}", LogLevel.VERYVERBOSE)
            if score >= t:
                Logger.Log(f"ImageComparator MATCH score={score}", LogLevel.VERBOSE)
                return entry["path"]
        Logger.Log("ImageComparator NO MATCH for " + character.name, LogLevel.VERBOSE)
        return False

    # ----------------------------------------
    # Histogram
    # ----------------------------------------

    @classmethod
    def _GetHistogram(cls, imgPath):
        if imgPath not in cls._portraitHistCache:
            cls._portraitHistCache[imgPath] = cls._ComputeFileHistogram(imgPath)
        return cls._portraitHistCache[imgPath]

    @classmethod
    def _ComputeFileHistogram(cls, imgPath):
        pixels = LoadImageBgr(imgPath)
        return cls._ComputeHist(pixels, pixels.shape[1], pixels.shape[0])

    # Client coordinates: the frame is the game's client area, so the AHK origin offset is not needed
    @classmethod
    def _ComputeScreenHistogram(cls, x1, y1, w, h):
        pixels = ScreenSnapshot.AreaPixels(x1, y1, w, h)
        return cls._ComputeHist(pixels, w, h)

    # 48-value normalized histogram: 16 bins each for R, G, B.
    @staticmethod
    def _ComputeHist(pixels, w, h):
        channels = pixels[:, :, :3].astype(np.uint8) >> 4
        hB = np.bincount(channels[:, :, 0].ravel(), minlength=BINS)
        hG = np.bincount(channels[:, :, 1].ravel(), minlength=BINS)
        hR = np.bincount(channels[:, :, 2].ravel(), minlength=BINS)

        total = w * h
        return np.concatenate([hR, hG, hB]) / total

    # Returns histogram intersection score 0-1. 1 = identical distributions.
    @staticmethod
    def _HistIntersection(h1, h2):
        return float(np.minimum(h1, h2).sum()) / 3
