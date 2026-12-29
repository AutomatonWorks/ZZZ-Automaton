import traceback

from automaton_commons.gui.overlay.StatusOverlay import StatusOverlay
from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import Click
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
from zzz_automaton.dailies.LibDailies import BatteryFull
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
    # The same button on the errand card to its right
    SECOND_TP_BUTTON = PixelDef("", Position.C, AspectRatio.U, "Dailies.SECOND_TP_BUTTON", {
        Resolution.FHD: [1701,  871, Offset.NONE],
        Resolution.QHD: [2282, 1166, Offset.NONE]
    })
    # From one errand card to the next
    CARD_STEP = {Resolution.FHD: 321, Resolution.QHD: 428}
    CLAIMED_MS = 2000

    class Claim:
        CHECK = PixelDef("0x3DC216", Position.C, AspectRatio.U, "Claim.CHECK", {
            Resolution.FHD: [1888, 302, Offset.NONE],
            Resolution.QHD: [2537, 403, Offset.NONE]
        })
        POINTS_300 = PixelDef("", Position.C, AspectRatio.U, "Claim.POINTS_300", {
            Resolution.FHD: [1616, 302, Offset.NONE],
            Resolution.QHD: [2172, 403, Offset.NONE]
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

    # The errand on a card (0: the first one) among this area's, or None. An OCR failure propagates to DoDailies
    # instead of reading as "all done".
    @classmethod
    def _ErrandOnCard(cls, card, areaDailies):
        startTime = TickCount()

        # Calculating the middle of the game client and defining a search rectangle around it
        gameSize = GetGameClientSize()
        gameOrigin = GetGameClientOrigin()
        baseHeight = _EntryHeight(gameSize[1])
        scale = ScreenScale()
        if baseHeight == Resolution.FHD:
            x = gameOrigin[0] + (gameSize[0] // 2) - 150 + (card * cls.CARD_STEP[Resolution.FHD])
            y = gameOrigin[1] + (gameSize[1] // 2) - 100 + 31  # 3.0 Comp adjustment
            w = 300
            h = 200
        elif baseHeight == Resolution.QHD:
            x = gameOrigin[0] + (gameSize[0] // 2) - ScaleToScreen(200 - (card * cls.CARD_STEP[Resolution.QHD]), scale)
            y = gameOrigin[1] + (gameSize[1] // 2) - ScaleToScreen(200 - 42, scale)  # 3.0 Comp adjustment
            w = ScaleToScreen(400, scale)
            h = ScaleToScreen(200, scale)

        # Scan the errand text once, then pick the first of this
        # area's dailies whose detection string is on screen.
        Logger.Log(f">>> OCR.FromRect scanning: x={x} y={y} w={w} h={h}", LogLevel.VERBOSE)
        # LibOCR.highlight(x, y, w, h, 500)
        result = OCR.FromRect(x, y, w, h, {"scale": 3, "monochrome": 150, "lang": Locale.OcrLanguage()})
        Logger.Log(f"OCR read: {result.text!r}", LogLevel.VERBOSE)

        errand = None
        for daily in areaDailies:
            try:
                result.FindString(Locale.GameText(daily.localeKey))
                errand = daily
                break
            except TargetError:
                pass

        Logger.Log("-------------------------------", LogLevel.DEBUG)
        Logger.Log(f"OCR detection took: {TickCount() - startTime} ms", LogLevel.VERBOSE)
        Logger.Log("+++ Next daily: " + (errand.localeKey if errand else "none"), LogLevel.DEBUG)
        Logger.Log("-------------------------------", LogLevel.DEBUG)
        return errand

    # The pending errand and its Go button. A skipped errand keeps its card, so the next one waits on the second.
    @classmethod
    def _NextErrand(cls, areaDailies, skippedErrands):
        errand = cls._ErrandOnCard(0, areaDailies)
        if (errand is None) and skippedErrands and areaDailies:
            return cls._ErrandOnCard(1, areaDailies), cls.SECOND_TP_BUTTON
        return errand, cls.TP_BUTTON

    # Returns False when the errand has to be skipped: it is out of this run, the others go on
    @staticmethod
    def _DoErrand(daily, areaDailies) -> bool:
        Logger.Log("Doing daily: " + daily.localeKey, LogLevel.DEBUG)
        StatusOverlay.Step(Locale.Get("step.errand").replace("{name}", daily.localeKey))
        try:
            daily.run()
        except BatteryFull:
            Logger.Log(f"Battery full, errand {daily.localeKey} skipped", LogLevel.WARN)
            areaDailies.remove(daily)
            return False
        return True

    @classmethod
    def DoDailies(cls):
        Logger.Log("+++ DoDailies Start", LogLevel.DEBUG)

        compendiumCheck = Game.CompendiumEXChecker()

        isDailiesUnlocked = Lock.IsUnlocked(Lock.DAILIES)
        isRiduUnlocked = Lock.IsUnlocked(Lock.RIDU_WEEKLY)

        areaID = GameIni.ValidateDailiesArea(AccountSettings.Read("DailiesArea", DailiesArea.SIXTH_STREET))
        areaDailies = cls.GetDailiesFor(areaID)
        skippedErrands = 0

        isInCity = IsInScreen(Game.PHONE_CIRCLE, 20000)
        if isInCity and (
            isDailiesUnlocked
            or (isRiduUnlocked or compendiumCheck)
        ):
            try:
                while True:
                    OpenByKey(Key.Compendium, Compendium.CLOSE_BUTTON, Game.PHONE_CIRCLE, 5000, 50, 20000, 0, 10)

                    nextDaily = None
                    goButton = cls.TP_BUTTON
                    if isDailiesUnlocked:
                        Compendium.ClickOnErrandsTab()
                        StatusOverlay.Step(Locale.Get("step.scanning_errands"))
                        Sleep(550)

                        nextDaily, goButton = cls._NextErrand(areaDailies, skippedErrands)

                    # If there's a pending daily, go for it:
                    # a dry run does not do the errand: it goes on to the claims as if every errand were done
                    if isDailiesUnlocked and nextDaily and not DryRun.Skip(f"errand {nextDaily.localeKey}", goButton):
                        # Click on Go or > button to open the teleport confirmation dialogue
                        Click(goButton, 250)
                        # a second click lands outside a "Not yet available" notice and closes it
                        if not Confirm.OPTION_1.Wait(400):
                            Click(goButton, 100)

                        if nextDaily.startsInGame:
                            IsInScreen(Game.PHONE_CIRCLE, 20000)
                        elif cls._ConfirmTeleport() is Confirm.OPTION_1:
                            # no teleport confirm but a one-button notice: "Not yet available"
                            cls._DropUnavailable(nextDaily, areaDailies)
                            skippedErrands += 1
                            # the compendium comes back once the notice has faded out
                            IsInScreen(Compendium.CLOSE_BUTTON, 3000, 10)
                            continue
                        if not cls._DoErrand(nextDaily, areaDailies):
                            skippedErrands += 1

                        BackToScreen(Game.PHONE_CIRCLE, 10, 1000, 0)
                    else:
                        # All dailies are done so we go do other things:
                        StatusOverlay.Step(Locale.Get("step.claiming_rewards"))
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
        elif not isInCity:
            Logger.Log("The city screen did not show up, dailies not checked", LogLevel.ERROR)
            GlobalReport.AddItem("failed", Report.DAILIES, Report.CITY_NOT_SHOWN)
        else:
            GlobalReport.AddItem("locked", Report.DAILIES, Report.ALREADY_CLAIMED)
            GlobalReport.AddItem("locked", Report.RIDU, Report.ALREADY_CLAIMED)
            GlobalReport.AddItem("locked", Report.TEMPLE, Report.ALREADY_CLAIMED)

        Logger.Log("+++ DoDailies End", LogLevel.DEBUG)

    # Clicks a mark of the points bar and closes what it opened; the compendium stays open whether it opened or not
    @staticmethod
    def _ClaimPoints(mark):
        Click(mark, 500)
        Sleep(400)
        BackToScreen(Compendium.CLOSE_BUTTON, 5, 500, 0, Game.PHONE_CIRCLE, Key.Compendium, 10)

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
            cls._ClaimPoints(cls.Claim.CHECK)
            if not cls.Claim.CHECK.Wait(cls.CLAIMED_MS):
                # an errand is still undone: claim what there is, and leave the dailies open for a later run
                Logger.Log("The 400 points are not claimed", LogLevel.WARN)
                cls._ClaimPoints(cls.Claim.POINTS_300)
                GlobalReport.AddItem("failed", Report.DAILIES, Report.DAILIES_NOT_FULL)
                Logger.Log("<---- ClaimDailies End", LogLevel.DEBUG)
                return

        Lock.UpdateLock(Lock.DAILIES)
        GlobalReport.AddItem("done", Report.DAILIES)
        Logger.Log("<---- ClaimDailies End", LogLevel.DEBUG)
