import traceback

from automaton_commons.LibCommon import Click, ClickUntil, SendKey
from automaton_commons.screen.capture.LibScreen import AspectRatio, GetGameCenter, Position, Resolution
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, ScreenNavError
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.config.IniValidator import IniValidator
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.AccountSettings import AccountSettings
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep
from zzz_automaton.Constants import Coffee
from zzz_automaton.dailies.LibDailies import DailyDescriptor, LibDailies
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Back, Confirm
from zzz_automaton.utils.hotkeys.Key import Key
from zzz_automaton.utils.locks.Lock import Lock
from zzz_automaton.utils.reporting.Report import GlobalReport, Report


class Waifei:
    class Dog:
        DICE_BOX = PixelDef("", Position.R, AspectRatio.U, "Dog.DICE_BOX", {
            Resolution.FHD: [1960, 450, Offset.NONE],
            Resolution.QHD: [2634, 600, Offset.NONE]
        })
        SWIPE_PROMPT = PixelDef("0xFFFFFF", Position.C, AspectRatio.U, "Dog.SWIPE_PROMPT", {
            Resolution.FHD: [1250, 972, 1310, 993, Offset.NONE],
            Resolution.QHD: [1680, 1296, 1760, 1324, Offset.NONE]
        })

    class Store:
        CHOICE = PixelDef("0xFFFFFF", Position.R, AspectRatio.U, "Store.CHOICE", {
            Resolution.FHD: [2100, 660, Offset.NONE], Resolution.WUXGA: [2100, 780, Offset.NONE],
            Resolution.QHD: [2822, 880, Offset.NONE], Resolution.WQXGA: [2822, 1040, Offset.NONE]
        })

    class Temple:
        BUSINESS_POLICY = PixelDef("0x2E6E4E", Position.L, AspectRatio.U, "Temple.BUSINESS_POLICY", {
            Resolution.FHD: [120,  967, 220, 1000, Offset.NONE],
            Resolution.QHD: [160, 1290, 300, 1330, Offset.NONE]
        })
        BUSINESS_LOG = PixelDef("0xFFFBE3", Position.L, AspectRatio.U, "Temple.BUSINESS_LOG", {
            Resolution.FHD: [1700, 155, Offset.NONE],
            Resolution.QHD: [2284, 207, Offset.NONE]
        })
        AUTO_MANAGE = PixelDef("0xFFFBE3", Position.C, AspectRatio.U, "Temple.AUTO_MANAGE", {
            Resolution.FHD: [1831, 146, Offset.NONE],    Resolution.WUXGA: [1831, 206, Offset.NONE],
            Resolution.QHD: [2460, 195, Offset.NONE], Resolution.WQXGA: [2460, 275, Offset.NONE]
        })

        START_STOP = PixelDef("0xFBEBC2", Position.C, AspectRatio.U, "Temple.START_STOP", {
            Resolution.FHD: [1492,  910, Offset.NONE], Resolution.WUXGA: [1492, 970, Offset.NONE],
            Resolution.QHD: [2005, 1213, Offset.NONE], Resolution.WQXGA: [2005, 1293, Offset.NONE]
        })
        CLAIM_REVENUE = PixelDef("0xFF0100", Position.C, AspectRatio.U, "Temple.CLAIM_REVENUE", {
            Resolution.FHD: [1423,  883, Offset.NONE], Resolution.WUXGA: [1423,  943, Offset.NONE],
            Resolution.QHD: [1912, 1177, Offset.NONE], Resolution.WQXGA: [1912, 1257, Offset.NONE]
        })
        CONFIRM = PixelDef("0xFBEBC2", Position.C, AspectRatio.U, "Temple.CONFIRM", {
            Resolution.FHD: [1285, 707, Offset.NONE],  Resolution.WUXGA: [1285, 767, Offset.NONE],
            Resolution.QHD: [1727, 943, Offset.NONE], Resolution.WQXGA: [1727, 1023, Offset.NONE]
        })

    @classmethod
    def GetDailies(cls):
        isManageTemple = IniValidator.ValidateBool(AccountSettings.Read("auto_temple", False))

        dailies = [
            DailyDescriptor("waifei.coffee", cls.GetCoffee, True),
            DailyDescriptor("waifei.ashuo", cls.ClaimAshuo, True),
            DailyDescriptor("waifei.video", cls.VideoStore, True),
        ]
        if isManageTemple:
            dailies.append(DailyDescriptor("waifei.temple", cls.ManageTemple, False, cls.DisableAutoTemple))
        return dailies

    # The temple is not open on this account yet: stop trying it on every run
    @staticmethod
    def DisableAutoTemple():
        Logger.Log("Suibian Temple is not available yet: turning Auto Temple off", LogLevel.INFO)
        AccountSettings.Write(0, "auto_temple")
        GlobalReport.AddItem("failed", Report.TEMPLE, Report.TEMPLE_UNAVAILABLE)

    @staticmethod
    def GetCoffee():
        Logger.Log("----> GetCoffee Waifei Start", LogLevel.DEBUG)

        coffeeSelection = LibDailies.ReadCoffeeSelection()

        # Walk forward a bit
        SendKey("w", 400)
        # Talk to Coff
        SendKey(Key.Interact)
        # Wait for the coffee choices to appear
        if ClickUntil(GetGameCenter(), LibDailies.COFFEE_CHOICE, 300, timeout=20000):
            Sleep(350)
            if coffeeSelection == Coffee.SPECIAL:
                SendKey("1")
            else:
                SendKey("2")
            # Wait for the coffee reward screen to appear
            LibDailies.WaitForCoffee()
        Logger.Log("<---- GetCoffee Waifei End", LogLevel.DEBUG)

    @classmethod
    def ClaimAshuo(cls):
        Logger.Log("----> ClaimAshuo Waifei Start", LogLevel.DEBUG)

        # Talk to the Doggo
        SendKey(Key.Interact)
        # Wait for the doggo screen
        if ClickUntil(GetGameCenter(), Back.NORMAL, 300, timeout=20000):
            Sleep(350)
            # Click on the chinese dice box
            Click(cls.Dog.DICE_BOX, 400)
            if not cls.Dog.SWIPE_PROMPT.Wait(5000, 12):
                return
            # The prompt fades in while the box is still dropping.
            Sleep(500)
            # Shake the box!
            center = GetGameCenter()
            centerW = center[0]
            centerH = center[1]
            radius = centerH - 100
            LibDailies.MouseCircle(centerW, centerH, radius, 10, 30)

            # Wait for the dog reward screen to appear
            Confirm.OPTION_1.Wait(5006)
        Logger.Log("<---- ClaimAshuo Waifei End", LogLevel.DEBUG)

    @classmethod
    def VideoStore(cls):
        Logger.Log("----> VideoStore Waifei Start", LogLevel.DEBUG)

        # Talk to Twentie
        SendKey(Key.Interact)
        # Wait for Twentie to stop yapping
        if ClickUntil(GetGameCenter(), cls.Store.CHOICE, 300, timeout=20000):
            Sleep(350)
            SendKey("1")
            LibDailies.OpenVideoStore()
        Logger.Log("<---- VideoStore Waifei End", LogLevel.DEBUG)

    @classmethod
    def ManageTemple(cls):
        Logger.Log("----> ManageTemple Start", LogLevel.DEBUG)

        try:
            # cls._teleport_to_temple()

            # If you are in the Auto-Manage screen you are either ready to claim or about to force a refresh
            Logger.Log("- Entered Auto-Manage screen", LogLevel.DEBUG)
            if not Back.WaitForBackNormalButton(60000):
                raise RuntimeError("Temple auto-manage screen did not open")

            # autoManage := this.Temple.AUTO_MANAGE.wait(207)
            if cls.Temple.BUSINESS_POLICY.Wait(207):
                Click(cls.Temple.BUSINESS_POLICY, 350)

            # if autoManage {
            DryRun.End("stop, claim and restart the temple management cycle", cls.Temple.START_STOP)
            Logger.Log("- Clicking Start|Stop Auto-Manage regardless of status", LogLevel.DEBUG)
            Click(cls.Temple.START_STOP, 100)
            if Confirm.OPTIONS_2.Click(500):
                Logger.Log("- Management Cycle: Stopped early", LogLevel.DEBUG)
            else:
                Logger.Log("- Management Cycle: Completed", LogLevel.DEBUG)
            if cls.Temple.CONFIRM.Wait(2003):
                Logger.Log("- Claimed temple rewards", LogLevel.DEBUG)
                Click(cls.Temple.CONFIRM, 500)
            Logger.Log("- Starting new Management Cycle", LogLevel.DEBUG)
            Click(cls.Temple.START_STOP, 500)
            GlobalReport.AddItem("done", Report.TEMPLE)
            Lock.UpdateLock(Lock.TEMPLE)
            # }
            # if you are not, that means you didn't start to auto manage yet.
            # else {
            #     Logger.Log("- There is no auto-managing going on", LogLevel.DEBUG)
            #     ; if Back.NORMAL.wait(1012) {
            #     Click(this.Temple.BUSINESS_POLICY, 350)
            #     ; if this.Temple.BusinessLog.wait(704) {
            #     ;     Click(this.Temple.AutoManage, 100)
            #     ; }
            #     if this.Temple.AUTO_MANAGE.wait(503) {
            #         Logger.Log("- Starting new Management Cycle", LogLevel.DEBUG)
            #         Click(this.Temple.START_STOP, 400)
            #     }
            #     GlobalReport.Add(Report.TEMPLE Report.DONE)
            #     Lock.UpdateLock(Lock.TEMPLE)
            # }
            BackToScreen(Game.PHONE_CIRCLE, 4, 900, 0)  # end in game

            Logger.Log("<---- ManageTemple End", LogLevel.DEBUG)
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            try:
                BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
            except ScreenNavError as navErr:
                GlobalReport.AddError(navErr)
            Game.EndScreen()

            # Report (including Error)
            GlobalReport.AddError(e)
            GlobalReport.EndReport()

    # Dead code: the only call (in ManageTemple) is commented out
    @classmethod
    def _TeleportToTemple(cls):
        Logger.Log("----> TeleportToTemple Start", LogLevel.DEBUG)

        templeAuto = False
        # Go to temple if you are autoing or not
        if Compendium.AUTO_MANAGING.Wait(507):
            Logger.Log("- Auto-temple detected", LogLevel.DEBUG)
            templeAuto = True
            Click(Compendium.AUTO_MANAGING, 150)
        else:
            Logger.Log("- Auto-temple NOT detected", LogLevel.DEBUG)
            templeAuto = False
            Click(Compendium.HEAD_TO_TEMPLE, 150)
        # Info: When already in Yunkui Area, the tp confirm wont appear and it will instantly teleport you
        Confirm.OPTIONS_2.Click(300)
        # Wait for the temple to load
        if templeAuto:
            cls.Temple.AUTO_MANAGE.Wait(20007)
        else:
            Back.NORMAL.Wait(20008)
        # If for some crazy reason the screen opens in the BusinessLog (maybe once a week?), escape it
        if cls.Temple.BUSINESS_LOG.Wait(506):
            SendKey("esc")
        Logger.Log("<---- TeleportToTemple End", LogLevel.DEBUG)
