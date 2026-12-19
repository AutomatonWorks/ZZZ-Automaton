from automaton_commons.LibCommon import Click, ClickUntil, SendKeyUntil
from automaton_commons.screen.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.ScreenNav import BackToScreen, IsInScreen
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.types.PixelGroup import AnyOf
from automaton_commons.utils.DryRun import DryRun
from automaton_commons.utils.Logger import Logger, LogLevel
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back, Confirm
from zzz_automaton.utils.Key import Key
from zzz_automaton.utils.Report import GlobalReport, Report

# the menu is already up when no new cycle showed; this only covers a slow draw after starting one
MENU_OPEN_MS = 3000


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
    SEASON_TASK_GREY_BAR = PixelDef("0x323232", Position.R, AspectRatio.U, "BattlePass.SEASON_TASK_GREY_BAR", {
        Resolution.FHD: [2280, 134, Offset.NONE], Resolution.WUXGA: [2280, 194, Offset.NONE],
        Resolution.QHD: [3064, 179, Offset.NONE], Resolution.WQXGA: [3064, 259, Offset.NONE]
    })
    SEASON_TASK_BUTTON = PixelDef("",         Position.R, AspectRatio.U, "BattlePass.SEASON_TASK_BUTTON", {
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
    CLAIM_ALL_REWARDS_BUTTON = PixelDef("",         Position.R, AspectRatio.U, "BattlePass.CLAIM_ALL_REWARDS_BUTTON", {
        Resolution.FHD: [2000, 1030, Offset.NONE], Resolution.WUXGA: [2000, 1090, Offset.NONE],
        Resolution.QHD: [2688, 1373, Offset.NONE], Resolution.WQXGA: [2688, 1453, Offset.NONE]
    })

    @classmethod
    def Claim(cls):
        Logger.Log("+++ Claim BattlePass Start", LogLevel.DEBUG)

        if IsInScreen(Game.PHONE_CIRCLE, 20000):
            battlepassKey = Key.BattlePass

            # Check if there's a red dot on the battlepass icon
            if Game.BattlePassEXChecker():
                # A new cycle shows its start popup instead of the menu
                opened = AnyOf(Back.NORMAL, cls.START_BATTLEPASS)
                SendKeyUntil(battlepassKey, opened)
                # There's a new battlepass cycle, click on the "Start the New Eridu City Fund" button
                if opened.matched is cls.START_BATTLEPASS:
                    Logger.Log("BP: New BP cycle", LogLevel.DEBUG)
                    if not DryRun.Skip("start the new battle pass cycle", Confirm.BOTTOM_RIGHT):
                        ClickUntil(Confirm.BOTTOM_RIGHT, Back.NORMAL, 1000)

                menuOpened = Back.WaitForBackNormalButton(MENU_OPEN_MS)
                if menuOpened:
                    Logger.Log("BP: Entered BP menu", LogLevel.DEBUG)
                    levelRewardsChecked = False
                    levelRewardsPending = False
                    # Click on the "Expansion pass" tab ONLY if there's a red exclamation or new tag
                    if not cls.EXP_TASK_GREY_BAR.Wait(302):
                        Logger.Log("BP: Entered Expansion tab", LogLevel.DEBUG)
                        Click(cls.EXP_TASK_BUTTON, 200)
                        # Click on "Season task" to discard any "New" tag
                        Logger.Log("BP: Entered Season task tab", LogLevel.DEBUG)
                        Click(cls.SEASON_TASK_BUTTON, 200)
                        # Click on "claim all"
                        if not DryRun.Skip("claim all battle pass tasks", cls.CLAIM_ALL_TASKS_BUTTON):
                            Click(cls.CLAIM_ALL_TASKS_BUTTON, 200)
                        # Go back to "Level rewards" tab if there's a red dot
                        levelRewardsChecked = True
                        if cls.LEVEL_REWARDS_EX.Wait(302):
                            Logger.Log("BP: Entered Level rewards tab", LogLevel.DEBUG)
                            Click(cls.LEVEL_REWARDS_BUTTON, 200)
                            levelRewardsPending = True
                    # If "Level rewards" has a red dot, click on "claim all"
                    if not levelRewardsChecked:
                        levelRewardsPending = cls.LEVEL_REWARDS_EX.Wait(303)
                    if levelRewardsPending:
                        Logger.Log("BP: Claiming all level rewards", LogLevel.DEBUG)
                        if not DryRun.Skip("claim all battle pass level rewards", cls.CLAIM_ALL_REWARDS_BUTTON):
                            Click(cls.CLAIM_ALL_REWARDS_BUTTON, 200)
                BackToScreen(Game.PHONE_CIRCLE, 10, 500, 0)
                if menuOpened:
                    GlobalReport.AddItem("done", Report.BATTLEPASS)
                else:
                    GlobalReport.AddItem("nothing", Report.BATTLEPASS, Report.NOTHING_TO_CLAIM)
            else:
                GlobalReport.AddItem("nothing", Report.BATTLEPASS, Report.NOTHING_TO_CLAIM)
        Logger.Log("+++ Claim BattlePass End", LogLevel.DEBUG)
