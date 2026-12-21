import math
from collections.abc import Callable
from dataclasses import dataclass

from automaton_commons.LibCommon import Click, SendKey
from automaton_commons.screen.GameInput import MouseMove, Send
from automaton_commons.screen.LibScreen import AspectRatio, IsUltrawide, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.AccountSettings import AccountSettings
from automaton_commons.utils.Logger import Logger, LogLevel
from yorha import Sleep, TickCount
from zzz_automaton.Constants import Coffee
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.types.State import State
from zzz_automaton.ui_navigation.Navigation import Confirm
from zzz_automaton.utils.GameIni import GameIni

# =======================================
# Shared daily helpers (cross-area)
# =======================================

@dataclass
class DailyDescriptor:
    # Shape of the AHK object { localeKey, run, startsInGame } every area's GetDailies() returns
    localeKey: str
    run: Callable[[], None]
    startsInGame: bool
    # called when the errand's Go gets "Not yet available"; without it that is an error
    onUnavailable: Callable[[], None] | None = None


class LibDailies:
    COFFEE_CHOICE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "LibDailies.COFFEE_CHOICE", {
        Resolution.FHD: [2096, 587, Offset.NONE], Resolution.WUXGA: [2096, 707, Offset.NONE],
        Resolution.QHD: [2816, 783, Offset.NONE], Resolution.WQXGA: [2816, 943, Offset.NONE]
    })

    class Store:
        REWARDS = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "Store.REWARDS", {
            Resolution.FHD: [ 913, 679, Offset.NONE],
            Resolution.QHD: [1227, 905, Offset.NONE]
        })
        PROMOTER = PixelDef("0x474747", Position.R, AspectRatio.U, "Store.PROMOTER", {
            Resolution.FHD: [1514, 756, Offset.NONE],
            Resolution.QHD: [2085, 970, Offset.NONE]
        })
        TAPE = PixelDef("0x474747", Position.R, AspectRatio.U, "Store.TAPE", {
            Resolution.FHD: [1800,  756, Offset.NONE],
            Resolution.QHD: [2426, 1008, Offset.NONE]
        })
        RECOMMEND = PixelDef("0x914AFF", Position.R, AspectRatio.U, "Store.RECOMMEND", {
            Resolution.FHD: [1947, 1030, Offset.NONE],
            Resolution.QHD: [2606, 1387, Offset.NONE]
        })
        OPEN = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "Store.OPEN", {  # English only (open)
            Resolution.FHD: [2315,  970, Offset.NONE],
            Resolution.QHD: [3120, 1300, Offset.NONE]
        })

    @staticmethod
    def ReadCoffeeSelection():
        gameState = State.GetInstance()

        coffeeSelection = GameIni.ValidateCoffee(AccountSettings.Read("coffee", Coffee.SPECIAL))

        # Special case for InteractiveAuto mode
        if gameState.IsInteractiveAuto():
            coffeeSelection = Coffee.ESPRESSO if gameState.IsEspresso() else Coffee.SPECIAL
        Logger.Log(f"Coffee choice: {coffeeSelection}", LogLevel.DEBUG)
        return coffeeSelection

    PROMOTER_ROWS = 3

    @staticmethod
    def PromoterColumnLimit():
        return 8 if IsUltrawide() else 6

    # Common tail of the video store errand, from the first reward screen after talking to the clerk
    @classmethod
    def OpenVideoStore(cls):
        # Wait for the reward screen to appear
        if cls.Store.REWARDS.Wait(3000):
            Sleep(850)
            SendKey("esc")
        # Check if we are in the store screen
        if cls.Store.OPEN.Wait(2999):
            Sleep(350)
            # Check for the select promoter button
            if cls.Store.PROMOTER.Wait(3001):
                # Click on the select promoter button
                Click(cls.Store.PROMOTER, 550)
                # Select a promoter by columns (vertical) and rows (horizontal) by that order
                col = GameIni.ValidatePromoter(AccountSettings.Read("promoter_column"), cls.PromoterColumnLimit(), "promoter.column_out_of_range")
                row = GameIni.ValidatePromoter(AccountSettings.Read("promoter_row"), cls.PROMOTER_ROWS, "promoter.row_out_of_range")
                cls.SelectPromoter(col, row, 550)
                # Check and click on the confirm promoter button
                if Confirm.BOTTOM_RIGHT.Wait(5001):
                    Click(Confirm.BOTTOM_RIGHT, 550)
            # Check for the tape button
            if cls.Store.TAPE.Wait(3000):
                # Click on a tape button
                Click(cls.Store.TAPE)
                # Check and click on the recommended tape button
                if cls.Store.RECOMMEND.Wait(5007):
                    Click(cls.Store.RECOMMEND, 550)
                # Check and click on a open video store button
                if cls.Store.OPEN.Wait(5008):
                    Click(cls.Store.OPEN, 550)
                # Check and click on a confirm button
                Confirm.OPTIONS_2.Click(300)

    @staticmethod
    def SelectPromoter(col=1, row=1, delay=500):
        tileW = Offset.PROMOTER_COLUMN.Get()
        tileH = Offset.PROMOTER_ROW.Get()
        startX = Offset.PROMOTER_X_START_POSITION.Get()
        startY = Offset.PROMOTER_Y_START_POSITION.GetY()

        # Compute center of tile
        x = startX + (col - 1) * tileW + tileW // 2
        y = startY + (row - 1) * tileH + tileH // 2

        Click([x, y], delay)

    # Draw a spiral startig from the center of cx and cy
    # loops: number of full spiral revolutions
    # stepsPerLoop: smaller = smoother
    # speed: delay in ms between each step
    @staticmethod
    def MouseSpiral(cx, cy, loops=8, stepsPerLoop=30, speed=0, tightness=1, maxRadius=250):
        startTime = TickCount()

        totalSteps = loops * stepsPerLoop
        totalRadius = maxRadius

        # Move to start and press mouse
        MouseMove(cx, cy)
        Sleep(25)
        Send("{LButton down}")
        Sleep(25)

        for index in range(1, totalSteps + 1):
            t = index / totalSteps
            angle = 2 * 3.14159265 * loops * t
            radius = totalRadius * (t ** tightness)
            x = cx + radius * math.cos(angle)
            y = cy + radius * math.sin(angle)
            MouseMove(x, y, speed)
            Sleep(16)
        Logger.Log(f"MouseSpiral Took: {TickCount() - startTime} ms", LogLevel.DEBUG)

        Send("{LButton up}")

    @staticmethod
    def MouseCircle(cx, cy, r, loops=3, stepsPerLoop=120, speed=0):
        startTime = TickCount()

        totalSteps = loops * stepsPerLoop

        # Move to starting point
        MouseMove(cx + r, cy)
        Sleep(25)
        Send("{LButton down}")
        Sleep(25)

        for index in range(1, totalSteps + 1):
            t = index / stepsPerLoop  # how many loops completed
            angle = 2 * 3.14159265 * t
            x = cx + r * math.cos(angle)
            y = cy + r * math.sin(angle)
            MouseMove(x, y, speed)
            Sleep(8)

        # back to start
        MouseMove(cx + r, cy, speed)
        Send("{LButton up}")

        Logger.Log(f"MouseCircle Took: {TickCount() - startTime} ms", LogLevel.DEBUG)
