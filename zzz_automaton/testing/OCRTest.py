from automaton_commons.libs.Ocr import OCR
from automaton_commons.screen.capture.LibOCR import LibOCR
from automaton_commons.screen.capture.LibScreen import GetGameClientOrigin, GetGameClientSize
from automaton_commons.screen.input.GameInput import MouseMove
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from yorha import TargetError, TickCount, WinActivate, WinWaitActive
from zzz_automaton.Constants import App


def OCRDailyTest():
    WinActivate("ahk_exe " + App.gameExecutable)
    WinWaitActive("ahk_exe " + App.gameExecutable)

    origin = GetGameClientOrigin()
    size   = GetGameClientSize()
    rectX, rectY = origin[0] + (size[0] // 2) - 150, origin[1] + (size[1] // 2) - 100
    w, h = 300, 200

    # OCR.FromRect(rectX, rectY, 300, 200, {"scale": 3, "monochrome": 150, "lang": "en-us"})
    cofFound = False
    dogFound = False
    vidFound = False
    try:
        result = OCR.FromRect(rectX, rectY, w, h, {"scale": 3, "monochrome": 150, "lang": "en-us"})

        startTime = TickCount()
        try:
            cofFound = result.FindString("Try 1 coffee")
        except TargetError:
            pass
        try:
            dogFound = result.FindString("Do a divination")
        except TargetError:
            pass
        try:
            vidFound = result.FindString("Open the video")
        except TargetError:
            pass

        Logger.Log("-------------------------------", LogLevel.DEBUG)
        Logger.Log(f"Finding the dailies took: {TickCount() - startTime} ms", LogLevel.DEBUG)
        Logger.Log("-------------------------------", LogLevel.DEBUG)

    except Exception as e:
        Logger.Log(f"Error during OCR: {e}", LogLevel.ERROR)
    # MouseMove is set to CoordMode Window, so no coordinate conversion necessary
    if cofFound:
        Logger.Log(f"Found coffee at: {cofFound.x}, {cofFound.y}", LogLevel.INFO)
        MouseMove(cofFound.x, cofFound.y)
        LibOCR.Highlight(cofFound.x, cofFound.y, cofFound.w, cofFound.h)
    if dogFound:
        Logger.Log(f"Found dog at: {dogFound.x}, {dogFound.y}", LogLevel.INFO)
        MouseMove(dogFound.x, dogFound.y)
        LibOCR.Highlight(dogFound.x, dogFound.y, dogFound.w, dogFound.h)
    if vidFound:
        Logger.Log(f"Found video at: {vidFound.x}, {vidFound.y}", LogLevel.INFO)
        MouseMove(vidFound.x, vidFound.y)
        LibOCR.Highlight(vidFound.x, vidFound.y, vidFound.w, vidFound.h)
