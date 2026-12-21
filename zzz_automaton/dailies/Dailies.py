import traceback

from automaton_commons.gui.overlay.StatusOverlay import StatusOverlay
from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import Click, SendKey
from automaton_commons.libs.Ocr import OCR
from automaton_commons.screen.capture.LibScreen import (
    AspectRatio,
    GetGameClientOrigin,
    GetGameClientSize,
    Position,
    Resolution,
    ScaleToScreen,
    ScreenScale,
)
from automaton_commons.screen.navigation.ScreenNav import BackToScreen, IsInScreen, OpenByKey, ScreenNavError
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.login.AccountSettings import AccountSettings
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep, TargetError, TickCount
from yorha.vision.Geometry import _EntryHeight
from yorha.vision.PixelGroup import AnyOf
from zzz_automaton.battle.modes.NotoriousHunt import NotoriousHunt
from zzz_automaton.dailies.RiduWeekly import RiduWeekly
from zzz_automaton.dailies.Roscaelifer import Roscaelifer
from zzz_automaton.dailies.SixthStreet import SixthStreet
from zzz_automaton.dailies.Waifei import Waifei
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.types.DailiesArea import DailiesArea
from zzz_automaton.ui_navigation.Compendium import Compendium
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Confirm
from zzz_automaton.utils.config.GameIni import GameIni
from zzz_automaton.utils.hotkeys.Key import Key
from zzz_automaton.utils.locks.Lock import Lock
from zzz_automaton.utils.reporting.Report import GlobalReport, Report

# =======================================
# Dailies orchestrator
# -
# Detects which dailies are pending and dispatches to the right locale
# (Waifei / SixthStreet / Roscaelifer). Mail, BattlePass, RiduWeekly and
# NotoriousHunt live in their own files; this file only coordinates.
# =======================================


class Dailies:
    TP_BUTTON = PixelDef("", Position.C, AspectRatio.U, "Dailies.TP_BUTTON", {
        Resolution.FHD: [1380,  871, Offset.NONE],
        Resolution.QHD: [1854, 1166, Offset.NONE]
    })

    class Claim:
        CHECK = PixelDef("0x3DC216", Position.C, AspectRatio.U, "Claim.CHECK", {
            Resolution.FHD: [1888, 302, Offset.NONE],
            Resolution.QHD: [2537, 403, Offset.NONE]
        })
        # WHITE = PixelDef("",            Position.C, AspectRatio.U, "Claim.WHITE",          {
        #     1080: [ 808, 281, Offset.NONE]
        # })
        # REWARD = PixelDef("",            Position.C, AspectRatio.U, "Claim.REWARD",         {
        #     1080: [1170, 717, Offset.NONE]
        # })
        # REWARD_PREVIEW = PixelDef("",            Position.C, AspectRatio.U, "Claim.REWARD_PREVIEW", {
        #     1080: [1758, 249, Offset.NONE]
        # })

    # Resolves the configured area id to its list of daily descriptors,
    # mirroring BattleMaster.GetCallbacksFor. Each descriptor is
    # DailyDescriptor(localeKey, run, startsInGame): localeKey is a Locale string id,
    # run is the bound function that performs the daily.
    @staticmethod
    def GetDailiesFor(areaID):
        if areaID == DailiesArea.SIXTH_STREET:
            return SixthStreet.GetDailies()
        if areaID == DailiesArea.WAIFEI:
            return Waifei.GetDailies()
        if areaID == DailiesArea.ROSCAELIFER:
            return Roscaelifer.GetDailies()
        return Waifei.GetDailies()

    # =======================================
    # Daily grind section
    # =======================================

    # Clicks whichever shows first after Go: the teleport confirm, or a one-button notice. The one clicked, or None.
    @staticmethod
    def _ConfirmTeleport():
        dialog = AnyOf(Confirm.OPTIONS_2, Confirm.OPTION_1)
        if not dialog.Wait(1000):
            return None
        if dialog.matched is Confirm.OPTIONS_2:
            Confirm.OPTIONS_2.Click(50)
        else:
            Confirm.OPTION_1.Click(50, 0, 150)
        return dialog.matched

    # The errand is out of this run; one that cannot be turned off is an error
    @staticmethod
    def _DropUnavailable(daily, areaDailies) -> None:
        Logger.Log(f"Errand {daily.localeKey} is not available yet", LogLevel.DEBUG)
        if daily.onUnavailable is None:
            raise RuntimeError(f"Errand {daily.localeKey} is not available yet")
        daily.onUnavailable()
        areaDailies.remove(daily)

    @classmethod
    def DoDailies(cls):
        Logger.Log("+++ DoDailies Start", LogLevel.DEBUG)

        compendiumCheck = Game.CompendiumEXChecker()

        isDailiesUnlocked = Lock.IsUnlocked(Lock.DAILIES)
        isRiduUnlocked = Lock.IsUnlocked(Lock.RIDU_WEEKLY)

        areaID = GameIni.ValidateDailiesArea(AccountSettings.Read("DailiesArea", DailiesArea.SIXTH_STREET))
        areaDailies = cls.GetDailiesFor(areaID)

        if IsInScreen(Game.PHONE_CIRCLE, 20000) and (
            isDailiesUnlocked
            or (isRiduUnlocked or compendiumCheck)
        ):
            try:
                while True:
                    OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)

                    nextDaily = None
                    if isDailiesUnlocked:
                        Compendium.ClickOnErrandsTab()
                        StatusOverlay.Step("Scanning errands")
                        Sleep(550)

                        startTime = TickCount()

                        # Calculating the middle of the game client and defining a search rectangle around it
                        gameSize = GetGameClientSize()
                        gameOrigin = GetGameClientOrigin()
                        baseHeight = _EntryHeight(gameSize[1])
                        scale = ScreenScale()
                        if baseHeight == Resolution.FHD:
                            x = gameOrigin[0] + (gameSize[0] // 2) - 150
                            y = gameOrigin[1] + (gameSize[1] // 2) - 100 + 31  # 3.0 Comp adjustment
                            w = 300
                            h = 200
                        elif baseHeight == Resolution.QHD:
                            x = gameOrigin[0] + (gameSize[0] // 2) - ScaleToScreen(200, scale)
                            y = gameOrigin[1] + (gameSize[1] // 2) - ScaleToScreen(200 - 42, scale)  # 3.0 Comp adjustment
                            w = ScaleToScreen(400, scale)
                            h = ScaleToScreen(200, scale)

                        # Scan the errand text once, then pick the first of this
                        # area's dailies whose detection string is on screen.
                        # An OCR failure propagates to the outer catch instead of reading as "all done".
                        Logger.Log(f">>> OCR.FromRect scanning: x={x} y={y} w={w} h={h}", LogLevel.DEBUG)
                        # LibOCR.highlight(x, y, w, h, 500)
                        result = OCR.FromRect(x, y, w, h, {"scale": 3, "monochrome": 150, "lang": "en-us"})
                        Logger.Log(f"OCR read: {result.text!r}", LogLevel.DEBUG)

                        for daily in areaDailies:
                            try:
                                result.FindString(Locale.Get(daily.localeKey))
                                nextDaily = daily
                                break
                            except TargetError:
                                pass

                        Logger.Log("-------------------------------", LogLevel.DEBUG)
                        Logger.Log(f"OCR detection took: {TickCount() - startTime} ms", LogLevel.DEBUG)
                        Logger.Log("+++ Next daily: " + (nextDaily.localeKey if nextDaily else "none"), LogLevel.DEBUG)
                        Logger.Log("-------------------------------", LogLevel.DEBUG)

                    # If there's a pending daily, go for it:
                    # a dry run does not do the errand: it goes on to the claims as if every errand were done
                    if isDailiesUnlocked and nextDaily and not DryRun.Skip(f"errand {nextDaily.localeKey}", cls.TP_BUTTON):
                        # Click on Go or > button to open the teleport confirmation dialogue
                        Click(cls.TP_BUTTON, 250)
                        # a second click lands outside a "Not yet available" notice and closes it
                        if not Confirm.OPTION_1.Wait(400):
                            Click(cls.TP_BUTTON, 100)

                        if nextDaily.startsInGame:
                            IsInScreen(Game.PHONE_CIRCLE, 20000)
                        elif cls._ConfirmTeleport() is Confirm.OPTION_1:
                            # no teleport confirm but a one-button notice: "Not yet available"
                            cls._DropUnavailable(nextDaily, areaDailies)
                            # the compendium comes back once the notice has faded out
                            IsInScreen(Compendium.CLOSE_BUTTON, 3000, 10)
                            continue
                        Logger.Log("Doing daily: " + nextDaily.localeKey, LogLevel.DEBUG)
                        StatusOverlay.Step("Errand: " + nextDaily.localeKey)
                        nextDaily.run()

                        BackToScreen(Game.PHONE_CIRCLE, 10, 1000, 0)
                    else:
                        # All dailies are done so we go do other things:
                        StatusOverlay.Step("Claiming rewards")
                        if isDailiesUnlocked:
                            Compendium.ClickOnErrandsTab()
                            cls.ClaimDailies()
                        else:
                            GlobalReport.AddItem("locked", Report.DAILIES, Report.ALREADY_CLAIMED)
                        if isRiduUnlocked or compendiumCheck:
                            Compendium.ClickOnErrandsTab()
                            RiduWeekly.ClaimRiduWeekly()
                        else:
                            GlobalReport.AddItem("locked", Report.RIDU, Report.ALREADY_CLAIMED)
                        Compendium.ClaimWeeklyEndgame()
                        NotoriousHunt.ClaimNotoriousHuntRewards()
                        BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)

                        Logger.Log("~~~~~~Breaking Dailies Loop!!!", LogLevel.DEBUG)
                        break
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
        else:
            GlobalReport.AddItem("locked", Report.DAILIES, Report.ALREADY_CLAIMED)
            GlobalReport.AddItem("locked", Report.RIDU, Report.ALREADY_CLAIMED)
            GlobalReport.AddItem("locked", Report.TEMPLE, Report.ALREADY_CLAIMED)

        Logger.Log("+++ DoDailies End", LogLevel.DEBUG)

    @classmethod
    def ClaimDailies(cls):
        Logger.Log("----> ClaimDailies Start", LogLevel.DEBUG)

        if cls.Claim.CHECK.Wait(102):
            Logger.Log("Dailies already claimed. You shouldn't even be here... re-locking!", LogLevel.DEBUG)
            Lock.UpdateLock(Lock.DAILIES)
            GlobalReport.AddItem("locked", Report.DAILIES, Report.ALREADY_CLAIMED)
            Logger.Log("<---- ClaimDailies End", LogLevel.DEBUG)
            return

        Logger.Log("Claiming dailies!", LogLevel.DEBUG)
        if not DryRun.Skip("claim the daily activity rewards", cls.Claim.CHECK):
            Click(cls.Claim.CHECK, 500)
            Sleep(400)
            SendKey("Esc")

        Lock.UpdateLock(Lock.DAILIES)
        GlobalReport.AddItem("done", Report.DAILIES)
        Logger.Log("<---- ClaimDailies End", LogLevel.DEBUG)
