import itertools
import traceback

from automaton_commons.gui.overlay.StatusOverlay import StatusOverlay
from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import Click, SendKey
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, IsInScreen, OpenByKey
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics import Logger as LoggerModule
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep
from zzz_automaton.Constants import InventoryTab
from zzz_automaton.screen.GameLabel import GameLabel
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Confirm
from zzz_automaton.utils.hotkeys.Key import Key


# =====================================================
# Functions to navigate through the bag
# =====================================================
class Bag:
    # Tabs
    BAG = PixelDef("0x2D2D2D", Position.R, AspectRatio.U, "Bag.BAG", {
        Resolution.FHD: [2001, 46, Offset.NONE], Resolution.WUXGA: [2001, 106, Offset.NONE],
        Resolution.QHD: [2689, 61, Offset.NONE], Resolution.WQXGA: [2689, 141, Offset.NONE]
    })
    WENGINES = PixelDef("0x000000", Position.R, AspectRatio.U, "Bag.WENGINES", {
        Resolution.FHD: [2015, 172, Offset.SCREEN_RATIO.Neg()],
        Resolution.QHD: [2708, 229, Offset.SCREEN_RATIO.Neg()]
    })
    DISCS = PixelDef("0x000000", Position.R, AspectRatio.U, "Bag.DISCS", {
        Resolution.FHD: [2106, 172, Offset.SCREEN_RATIO.Neg()],
        Resolution.QHD: [2830, 229, Offset.SCREEN_RATIO.Neg()]
    })

    # Commons
    DISMANTLE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "Bag.DISMANTLE", {
        Resolution.FHD: [2453, 46, Offset.NONE], Resolution.WUXGA: [2453, 106, Offset.NONE],
        Resolution.QHD: [3296, 61, Offset.NONE], Resolution.WQXGA: [3296, 141, Offset.NONE]
    })
    BARDIC_NEEDLE = PixelDef("0x00BAFF", Position.L, AspectRatio.U, "Bag.BARDIC_NEEDLE", {
        Resolution.FHD: [120, 1000, Offset.NONE],
        Resolution.QHD: [161, 1333, Offset.NONE]
    })

    DESTROY = PixelDef("", Position.L, AspectRatio.U, "Bag.DESTROY", {
        Resolution.FHD: [420, 930, Offset.NONE],
        Resolution.QHD: [564, 1240, Offset.NONE]
    })
    QUICK_SELECT = PixelDef("", Position.L, AspectRatio.U, "Bag.QUICK_SELECT", {
        Resolution.FHD: [250, 1020, Offset.SCREEN_RATIO.Neg()],
        Resolution.QHD: [336, 1360, Offset.SCREEN_RATIO.Neg()]
    })
    CONFIRM = PixelDef("", Position.C, AspectRatio.U, "Bag.CONFIRM", {
        Resolution.FHD: [1450, 756, Offset.SCREEN_RATIO.Neg()],
        Resolution.QHD: [1948, 1008, Offset.SCREEN_RATIO.Neg()]
    })

    # Wengine
    QUICK_SELECT_B = PixelDef("", Position.C, AspectRatio.U, "Bag.QUICK_SELECT_B", {
        Resolution.FHD: [1110, 530, Offset.SCREEN_RATIO.Neg()],
        Resolution.QHD: [1492, 707, Offset.SCREEN_RATIO.Neg()]
    })
    RECYCLE_WENGINE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "Bag.RECYCLE_WENGINE", {
        Resolution.FHD: [2362, 907, Offset.NONE],
        Resolution.QHD: [3174, 1209, Offset.NONE]
    })

    # Discs
    QUICK_DISCARD = PixelDef("", Position.C, AspectRatio.U, "Bag.QUICK_DISCARD", {
        Resolution.FHD: [1100, 480, Offset.SCREEN_RATIO.Neg()],
        Resolution.QHD: [1478, 640, Offset.SCREEN_RATIO.Neg()]
    })
    QUICK_SELECT_A = PixelDef("", Position.C, AspectRatio.U, "Bag.QUICK_SELECT_A", {
        Resolution.FHD: [1450, 590, Offset.SCREEN_RATIO.Neg()],
        Resolution.QHD: [1948, 787, Offset.SCREEN_RATIO.Neg()]
    })
    RECYCLE_DISCS = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "Bag.RECYCLE_DISCS", {
        Resolution.FHD: [2336, 899, Offset.NONE],
        Resolution.QHD: [3139, 1199, Offset.NONE]
    })
    # The German label of both buttons, white once something is selected
    RECYCLE_DE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "Bag.RECYCLE_DE", {
        Resolution.FHD: [2290, 890, 2425, 916, Offset.NONE],
        Resolution.QHD: [3080, 1186, 3260, 1222, Offset.NONE]
    })

    @classmethod
    def RecycleWengine(cls) -> None:
        Logger.Log("----> RecycleWengine Start", LogLevel.DEBUG)
        StatusOverlay.Step(Locale.Get("step.recycling_w_engines"))
        recycle = GameLabel(cls.RECYCLE_WENGINE, cls.RECYCLE_DE)
        try:
            Click(cls.DESTROY)
            for roundNumber in itertools.count(1):
                Logger.Log(f"Wengine deletion round {roundNumber}", LogLevel.DEBUG)
                if IsInScreen(cls.DISMANTLE, 5000):
                    Click(cls.QUICK_SELECT, 300)
                    Click(cls.QUICK_SELECT_B, 300)
                    Click(cls.CONFIRM, 300)
                # Wait for the Quick Select screen to disappear.
                IsInScreen(cls.DISMANTLE, 50000)
                # if something can be recycled click on it
                if recycle.Wait(1001, 0, LoggerModule.LOG_WAIT):
                    if DryRun.Skip("recycle the quick-selected W-Engines", recycle):
                        break
                    Click(recycle, 600)
                    if Confirm.OPTION_1.Wait(5000, 0, LoggerModule.LOG_WAIT):
                        Sleep(400)
                        SendKey("Esc")
                else:
                    break
            SendKey("Esc")
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            return
        Logger.Log("<---- RecycleWengine End", LogLevel.DEBUG)

    @classmethod
    def DismantleDiscs(cls, bardic: bool = False) -> None:
        Logger.Log("----> DismantleDiscs Start", LogLevel.DEBUG)
        StatusOverlay.Step(Locale.Get("step.dismantling_discs"))
        recycle = GameLabel(cls.RECYCLE_DISCS, cls.RECYCLE_DE)
        try:
            Click(cls.BARDIC_NEEDLE if bardic else cls.DESTROY)
            for roundNumber in itertools.count(1):
                Logger.Log(f"Drive Disc deletion round {roundNumber}", LogLevel.DEBUG)
                if IsInScreen(cls.DISMANTLE, 5000):
                    Click(cls.QUICK_SELECT, 300)
                    Click(cls.QUICK_DISCARD, 300)
                    Click(cls.QUICK_SELECT_A, 300)
                    Click(cls.CONFIRM, 300)
                # Wait for the Quick Select screen to disappear.
                IsInScreen(cls.DISMANTLE, 50000)
                # if something can be recycled click on it
                if recycle.Wait(1001, 0, LoggerModule.LOG_WAIT):
                    if DryRun.Skip("dismantle the quick-selected Drive Discs", recycle):
                        break
                    Click(recycle, 600)
                    Confirm.OPTIONS_2.Click(300)
                    if Confirm.OPTION_1.Wait(5000, 0, LoggerModule.LOG_WAIT):
                        Sleep(400)
                        SendKey("Esc")
                else:
                    break
            SendKey("Esc")
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            return
        Logger.Log("<---- DismantleDiscs End", LogLevel.DEBUG)

    @classmethod
    def ClickOnStorageTab(cls, selected: int) -> None:
        Logger.Log("----> ClickOnStorageTab Start", LogLevel.DEBUG)
        Sleep(1000)
        if selected == InventoryTab.WENGINES:
            Click(cls.WENGINES)
            Sleep(500)
        elif selected == InventoryTab.DISCS:
            Click(cls.DISCS)
            Sleep(500)
        Logger.Log("<---- ClickOnStorageTab End", LogLevel.DEBUG)

    # Selector to clean the inventory
    @classmethod
    def CleanInventory(cls, mode: int = 0) -> None:
        Logger.Log("----> CleanInventory Start", LogLevel.DEBUG)

        if mode == InventoryTab.WENGINES:
            OpenByKey(Key.Bag, cls.BAG, Game.PHONE_CIRCLE, 5000, 500, 500, 500)
            cls.RecycleWengine()
            BackToScreen(Game.PHONE_CIRCLE, 10, 900, 0)
        elif mode == InventoryTab.DISCS:
            OpenByKey(Key.Bag, cls.BAG, Game.PHONE_CIRCLE, 5000, 500, 500, 500)
            cls.ClickOnStorageTab(InventoryTab.DISCS)
            cls.DismantleDiscs()
            BackToScreen(Game.PHONE_CIRCLE, 10, 900, 0)
        elif mode == InventoryTab.ALL:
            OpenByKey(Key.Bag, cls.BAG, Game.PHONE_CIRCLE, 5000, 500, 500, 500)
            cls.RecycleWengine()
            cls.ClickOnStorageTab(InventoryTab.DISCS)
            cls.DismantleDiscs()
            BackToScreen(Game.PHONE_CIRCLE, 10, 900, 0)
        else:
            if IsInScreen(cls.BAG, 107):
                if IsInScreen(cls.WENGINES, 100):
                    cls.RecycleWengine()
                elif IsInScreen(cls.DISCS, 100):
                    cls.DismantleDiscs()
            elif IsInScreen(cls.BARDIC_NEEDLE, 111):
                cls.DismantleDiscs(True)
        Logger.Log("<---- CleanInventory End", LogLevel.DEBUG)
