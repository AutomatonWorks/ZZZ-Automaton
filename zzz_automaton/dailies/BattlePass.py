from automaton_commons.LibCommon import Click, ClickUntil, SendKeyUntil
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, IsInScreen
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha.vision.PixelGroup import AllOf, AnyOf
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back, Confirm
from zzz_automaton.utils.hotkeys.Key import Key
from zzz_automaton.utils.locks.Lock import Lock
from zzz_automaton.utils.reporting.Report import GlobalReport, Report

# the menu is already up when no new cycle showed; this only covers a slow draw after starting one
MENU_OPEN_MS = 3000
# an open tab pulses between yellow and lime
OPEN_TAB_COLOR = "0xC6CA00"
OPEN_TAB_VARIATION = 64
TAB_CLICK_MS = 300
TAB_OPEN_MS = 5000


class BattlePass:
    START_BATTLEPASS = PixelDef("0xFEF9D7", Position.C, AspectRatio.U, "BattlePass.START_BATTLEPASS", {
        Resolution.FHD: [1300, 121, Offset.NONE], Resolution.WUXGA: [1845, 93, Offset.NONE],
        Resolution.QHD: [1745, 162, Offset.NONE], Resolution.WQXGA: [2486, 124, Offset.NONE]
    })
    EXP_TASK_GREY_BAR = PixelDef("0x313131", Position.R, AspectRatio.U, "BattlePass.EXP_TASK_GREY_BAR", {
        Resolution.FHD: [2067, 26, Offset.NONE], Resolution.WUXGA: [2067, 86, Offset.NONE],
        Resolution.QHD: [2778, 35, Offset.NONE], Resolution.WQXGA: [2778, 115, Offset.NONE]
    })
    EXP_TASK_BUTTON = PixelDef("",         Position.R, AspectRatio.U, "BattlePass.EXP_TASK_BUTTON", {
        Resolution.FHD: [2150, 50, Offset.NONE], Resolution.WUXGA: [2150, 110, Offset.NONE],
        Resolution.QHD: [2889, 67, Offset.NONE], Resolution.WQXGA: [2889, 147, Offset.NONE]
    })
    EXP_TASK_OPEN = PixelDef(OPEN_TAB_COLOR, Position.R, AspectRatio.U, "BattlePass.EXP_TASK_OPEN", {
        Resolution.FHD: [2150, 50, Offset.NONE], Resolution.WUXGA: [2150, 110, Offset.NONE],
        Resolution.QHD: [2889, 67, Offset.NONE], Resolution.WQXGA: [2889, 147, Offset.NONE]
    })
    SEASON_TASK_GREY_BAR = PixelDef("0x323232", Position.R, AspectRatio.U, "BattlePass.SEASON_TASK_GREY_BAR", {
        Resolution.FHD: [2280, 134, Offset.NONE], Resolution.WUXGA: [2280, 194, Offset.NONE],
        Resolution.QHD: [3064, 179, Offset.NONE], Resolution.WQXGA: [3064, 259, Offset.NONE]
    })
    SEASON_TASK_BUTTON = PixelDef("",         Position.R, AspectRatio.U, "BattlePass.SEASON_TASK_BUTTON", {
        Resolution.FHD: [2370, 160, Offset.NONE], Resolution.WUXGA: [2370, 220, Offset.NONE],
        Resolution.QHD: [3185, 213, Offset.NONE], Resolution.WQXGA: [3185, 293, Offset.NONE]
    })
    SEASON_TASK_OPEN = PixelDef(OPEN_TAB_COLOR, Position.R, AspectRatio.U, "BattlePass.SEASON_TASK_OPEN", {
        Resolution.FHD: [2370, 160, Offset.NONE], Resolution.WUXGA: [2370, 220, Offset.NONE],
        Resolution.QHD: [3185, 213, Offset.NONE], Resolution.WQXGA: [3185, 293, Offset.NONE]
    })
    CLAIM_ALL_TASKS_BUTTON = PixelDef("",         Position.R, AspectRatio.U, "BattlePass.CLAIM_ALL_TASKS_BUTTON", {
        Resolution.FHD: [2400, 1030, Offset.NONE], Resolution.WUXGA: [2400, 1090, Offset.NONE],
        Resolution.QHD: [3225, 1373, Offset.NONE], Resolution.WQXGA: [3225, 1453, Offset.NONE]
    })
    LEVEL_REWARDS_EX = PixelDef("0xFF0100", Position.R, AspectRatio.U, "BattlePass.LEVEL_REWARDS_EX", {
        Resolution.FHD: [1845, 33, Offset.NONE], Resolution.WUXGA: [1845, 93, Offset.NONE],
        Resolution.QHD: [2486, 44, Offset.NONE], Resolution.WQXGA: [2486, 124, Offset.NONE]
    })
    LEVEL_REWARDS_BUTTON = PixelDef("",         Position.R, AspectRatio.U, "BattlePass.LEVEL_REWARDS_BUTTON", {
        Resolution.FHD: [1920, 50, Offset.NONE], Resolution.WUXGA: [1920, 110, Offset.NONE],
        Resolution.QHD: [2580, 67, Offset.NONE], Resolution.WQXGA: [2580, 147, Offset.NONE]
    })
    # Below the label: its text turns black on the open tab
    LEVEL_REWARDS_OPEN = PixelDef(OPEN_TAB_COLOR, Position.R, AspectRatio.U, "BattlePass.LEVEL_REWARDS_OPEN", {
        Resolution.FHD: [1920, 74, Offset.NONE], Resolution.WUXGA: [1920, 134, Offset.NONE],
        Resolution.QHD: [2580, 98, Offset.NONE], Resolution.WQXGA: [2580, 178, Offset.NONE]
    })
    CLAIM_ALL_REWARDS_BUTTON = PixelDef("",         Position.R, AspectRatio.U, "BattlePass.CLAIM_ALL_REWARDS_BUTTON", {
        Resolution.FHD: [2000, 1030, Offset.NONE], Resolution.WUXGA: [2000, 1090, Offset.NONE],
        Resolution.QHD: [2688, 1373, Offset.NONE], Resolution.WQXGA: [2688, 1453, Offset.NONE]
    })

    OFFER_CLOSE = PixelDef("0xE9611E", Position.C, AspectRatio.U, "BattlePass.OFFER_CLOSE", {
        Resolution.FHD: [2046, 115, 2066, 135, Offset.NONE],
        Resolution.WUXGA: [2046, 175, 2066, 195, Offset.NONE],
        Resolution.QHD: [2744, 156, 2764, 176, Offset.NONE],
        Resolution.WQXGA: [2744, 236, 2764, 256, Offset.NONE],
    })
    OFFER_LOGO = PixelDef("0x4ABE94", Position.C, AspectRatio.U, "BattlePass.OFFER_LOGO", {
        Resolution.FHD: [1225, 115, 1245, 135, Offset.NONE],
        Resolution.WUXGA: [1225, 175, 1245, 195, Offset.NONE],
        Resolution.QHD: [1650, 156, 1670, 176, Offset.NONE],
        Resolution.WQXGA: [1650, 236, 1670, 256, Offset.NONE],
    })
    REWARD_BACK = PixelDef("0xFF5D00", Position.C, AspectRatio.U, "BattlePass.REWARD_BACK", {
        Resolution.FHD: [915, 770, 935, 790, Offset.NONE],
        Resolution.WUXGA: [915, 830, 935, 850, Offset.NONE],
        Resolution.QHD: [1236, 1030, 1256, 1050, Offset.NONE],
        Resolution.WQXGA: [1236, 1110, 1256, 1130, Offset.NONE],
    })
    REWARD_CHECK = PixelDef("0x00CC0D", Position.C, AspectRatio.U, "BattlePass.REWARD_CHECK", {
        Resolution.FHD: [1411, 770, 1431, 790, Offset.NONE],
        Resolution.WUXGA: [1411, 830, 1431, 850, Offset.NONE],
        Resolution.QHD: [1898, 1030, 1918, 1050, Offset.NONE],
        Resolution.WQXGA: [1898, 1110, 1918, 1130, Offset.NONE],
    })
    CANCEL = PixelDef("", Position.C, AspectRatio.U, "BattlePass.CANCEL", {
        Resolution.FHD: [1051, 780, Offset.NONE],
        Resolution.WUXGA: [1051, 840, Offset.NONE],
        Resolution.QHD: [1415, 1040, Offset.NONE],
        Resolution.WQXGA: [1415, 1120, Offset.NONE],
    })
    OFFER = AllOf(OFFER_CLOSE, OFFER_LOGO)
    REWARDS = AllOf(REWARD_BACK, REWARD_CHECK)

    @classmethod
    def Open(cls):
        checkPatch = Lock.IsUnlocked(Lock.NEW_PATCH_BP)
        pending = [cls.OFFER, cls.REWARDS] if checkPatch else []
        opened = AnyOf(*pending, cls.START_BATTLEPASS, Back.NORMAL)
        if not SendKeyUntil(Key.BattlePass, opened):
            return False

        screen = opened.matched
        while True:
            if screen is Back.NORMAL:
                # The menu can draw before the next popup.
                delayed = AnyOf(*pending)
                if not pending or not delayed.Wait(1000, 5):
                    if not Back.WaitForBackNormalButton(MENU_OPEN_MS):
                        return False
                    if checkPatch:
                        Lock.UpdateLock(Lock.NEW_PATCH_BP)
                    return True
                screen = delayed.matched

            if screen is cls.START_BATTLEPASS:
                Logger.Log("BP: New BP cycle", LogLevel.DEBUG)
                if DryRun.Skip("start the new battle pass cycle", Confirm.BOTTOM_RIGHT):
                    return False
                target = AnyOf(*pending, Back.NORMAL)
                ClickUntil(Confirm.BOTTOM_RIGHT, target, 1000)
            else:
                pending.remove(screen)
                if screen is cls.OFFER:
                    Back.Once()
                else:
                    Click(cls.CANCEL)
                target = AnyOf(*pending, Back.NORMAL)
                if not target.Wait(MENU_OPEN_MS):
                    return False
            screen = target.matched

    @staticmethod
    def _OpenTab(name, button, openTab) -> bool:
        if ClickUntil(button, openTab, TAB_CLICK_MS, OPEN_TAB_VARIATION, TAB_OPEN_MS, raiseOnTimeout=False):
            Logger.Log(f"BP: Entered {name} tab", LogLevel.DEBUG)
            return True
        Logger.Log(f"BP: The {name} tab did not open", LogLevel.ERROR)
        return False

    # Level rewards has another button where the tasks have "Claim all": nothing is clicked unless the tab opened
    @classmethod
    def _ClaimTasks(cls) -> bool:
        if not cls._OpenTab("Expansion", cls.EXP_TASK_BUTTON, cls.EXP_TASK_OPEN):
            return False
        # Opening "Season task" discards any "New" tag; "claim all" is in the same place on every task tab
        cls._OpenTab("Season task", cls.SEASON_TASK_BUTTON, cls.SEASON_TASK_OPEN)
        if not DryRun.Skip("claim all battle pass tasks", cls.CLAIM_ALL_TASKS_BUTTON):
            Click(cls.CLAIM_ALL_TASKS_BUTTON, 200)
        return True

    # The menu opens on "Level rewards". False when a tab did not open.
    @classmethod
    def _ClaimAll(cls) -> bool:
        # The bar is grey unless the tab has a red exclamation or a "New" tag
        hasTasks = not cls.EXP_TASK_GREY_BAR.Wait(302)
        if hasTasks and (not cls._ClaimTasks()):
            return False
        if not cls.LEVEL_REWARDS_EX.Wait(302):
            return True
        if hasTasks and (not cls._OpenTab("Level rewards", cls.LEVEL_REWARDS_BUTTON, cls.LEVEL_REWARDS_OPEN)):
            return False
        Logger.Log("BP: Claiming all level rewards", LogLevel.DEBUG)
        if not DryRun.Skip("claim all battle pass level rewards", cls.CLAIM_ALL_REWARDS_BUTTON):
            Click(cls.CLAIM_ALL_REWARDS_BUTTON, 200)
        return True

    @classmethod
    def Claim(cls):
        Logger.Log("+++ Claim BattlePass Start", LogLevel.DEBUG)

        if IsInScreen(Game.PHONE_CIRCLE, 20000):
            # Check if there's a red dot on the battlepass icon
            if Game.BattlePassEXChecker():
                menuOpened = cls.Open()
                tabsOpened = True
                if menuOpened:
                    Logger.Log("BP: Entered BP menu", LogLevel.DEBUG)
                    tabsOpened = cls._ClaimAll()
                BackToScreen(Game.PHONE_CIRCLE, 10, 500, 0)
                if not menuOpened:
                    Logger.Log("BP: The menu did not open", LogLevel.ERROR)
                    GlobalReport.AddItem("failed", Report.BATTLEPASS, Report.BP_NOT_OPENED)
                elif tabsOpened:
                    GlobalReport.AddItem("done", Report.BATTLEPASS)
                else:
                    GlobalReport.AddItem("failed", Report.BATTLEPASS, Report.BP_TAB_NOT_OPENED)
            else:
                GlobalReport.AddItem("nothing", Report.BATTLEPASS, Report.NOTHING_TO_CLAIM)
        else:
            Logger.Log("BP: The city screen did not show up, not checked", LogLevel.ERROR)
            GlobalReport.AddItem("failed", Report.BATTLEPASS, Report.CITY_NOT_SHOWN)
        Logger.Log("+++ Claim BattlePass End", LogLevel.DEBUG)
