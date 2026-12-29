import traceback

from automaton_commons.gui.overlay.StatusOverlay import StatusOverlay
from automaton_commons.i18n.Locale import Locale
from automaton_commons.LibCommon import AddOffset, Click, ClickUntil, SendKeyUntil
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.screen.navigation.ScreenNav import (
    UI_TIMEOUT_MS,
    BackToScreen,
    ScreenNavError,
    WaitSettled,
)
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.diagnostics.Logger import Logger, LogLevel
from automaton_commons.utils.macros.DryRun import DryRun
from yorha import Sleep
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Confirm
from zzz_automaton.ui_navigation.Outposts import Outposts
from zzz_automaton.utils.reporting.Report import GlobalReport, Report

MANAGE_RETRY_MS = 1500
MANAGE_OPEN_MS = 10000
MANAGE_BADGE_MS = 1000
CLAIM_BADGE_MS = 1500
# the reward popup slides in: input before it settles does nothing
POPUP_READY_MS = 500
# long enough for the popup to go: one Esc too many leaves Manage Commission
POPUP_RETRY_MS = 2000
POPUP_ATTEMPTS = 5


# Rewards of finished commissions that were left unclaimed: Intel Board > Manage
class OutpostRewards:
    MANAGE = PixelDef("0xFFC300", Position.R, AspectRatio.U, "OutpostRewards.MANAGE", {
        Resolution.FHD: [1912, 1014, 1941, 1043, Offset.NONE],
        Resolution.QHD: [2577, 1352, 2615, 1390, Offset.NONE]
    })
    # Red mark of Manage while there is a reward to claim
    MANAGE_BADGE = PixelDef("0xFF0100", Position.R, AspectRatio.U, "OutpostRewards.MANAGE_BADGE", {
        Resolution.FHD: [1950, 989, 1976, 1012, Offset.NONE],
        Resolution.QHD: [2629, 1320, 2660, 1348, Offset.NONE]
    })
    # Yellow icon of Post Commission, bottom left only in Manage Commission
    MANAGE_SCREEN = PixelDef("0xFFC300", Position.L, AspectRatio.U, "OutpostRewards.MANAGE_SCREEN", {
        Resolution.FHD: [80, 1014, 110, 1043, Offset.NONE],
        Resolution.QHD: [107, 1353, 146, 1390, Offset.NONE]
    })
    # Deletion Record takes the place of Claim once the selected reward is claimed; only Claim has the red mark
    CLAIM_BADGE = PixelDef("0xFF0100", Position.R, AspectRatio.U, "OutpostRewards.CLAIM_BADGE", {
        Resolution.FHD: [2230, 989, 2255, 1011, Offset.NONE],
        Resolution.QHD: [3001, 1320, 3032, 1347, Offset.NONE]
    })
    CLAIM = PixelDef("", Position.R, AspectRatio.U, "OutpostRewards.CLAIM", {
        Resolution.FHD: [2353, 1029, Offset.NONE],
        Resolution.QHD: [3164, 1372, Offset.NONE]
    })
    # Red marks down the left edge of the commission list
    ROW_BADGE = PixelDef("0xFE0201", Position.L, AspectRatio.U, "OutpostRewards.ROW_BADGE", {
        Resolution.FHD: [75, 210, 120, 930, Offset.NONE],
        Resolution.QHD: [100, 280, 160, 1240, Offset.NONE]
    })

    def __init__(self) -> None:
        self.claimed = 0
        self.failed = False

    # The dailies' step: from the open world and back, only when the shortcut wheel has a red mark
    @classmethod
    def Claim(cls) -> None:
        rewards = cls()
        BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
        if Game.ShortcutWheelEXChecker():
            rewards.ClaimPending()
            BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
        rewards.AddToReport()

    # Ends in the Intel Board. Never raises: a reward that cannot be claimed must not end the run around it.
    def ClaimPending(self) -> None:
        Logger.Log("+++ ClaimPending outpost rewards Start", LogLevel.DEBUG)
        StatusOverlay.Step(Locale.Get("step.outpost_rewards"))
        self.failed = False
        try:
            self._ReachBoard()
            if self._OnBoard(self.MANAGE_BADGE).Wait(MANAGE_BADGE_MS):
                ClickUntil(self._OnBoard(self.MANAGE), self.MANAGE_SCREEN, MANAGE_RETRY_MS, 0, MANAGE_OPEN_MS)
                self._ClaimAll()
                Outposts.BackToIntelBoard(10, 1000)
        except Exception as e:
            Logger.Log(str(e), LogLevel.ERROR)
            Logger.Log(traceback.format_exc(), LogLevel.ERROR)
            self.failed = True
            Outposts.BackToIntelBoard(10, 1000)
        Logger.Log("+++ ClaimPending outpost rewards End", LogLevel.DEBUG)

    def AddToReport(self) -> None:
        if self.failed:
            GlobalReport.AddItem("failed", Report.OUTPOST_REWARDS,
                                 Report.Commissions(self.claimed) + ", " + Report.OUTPOST_REWARD_NOT_CLAIMED)
        elif self.claimed > 0:
            GlobalReport.AddItem("done", Report.OUTPOST_REWARDS, Report.Commissions(self.claimed))
        else:
            GlobalReport.AddItem("nothing", Report.OUTPOST_REWARDS, Report.NOTHING_TO_CLAIM)

    @staticmethod
    def _ReachBoard() -> None:
        if Outposts.IsInIntelBoard():
            return
        BackToScreen(Game.PHONE_CIRCLE, 10, 1400, 0)
        Outposts.OpenIntelBoard()
        if not Outposts.IsInIntelBoard(UI_TIMEOUT_MS):
            raise ScreenNavError("Couldn't get into the Intel Board")

    # The board's buttons sit further right while it has no commissions
    @staticmethod
    def _OnBoard(button: PixelDef):
        if Outposts.State.COMMISSIONS_AVAILABLE:
            return button
        return AddOffset(button.Get(), Offset.NO_COMMISSIONS_OFFSET.Get(), 0)

    def _ClaimAll(self) -> None:
        while self._SelectClaimable():
            if DryRun.Skip("claim an outpost reward", self.CLAIM_BADGE):
                return
            # a single click: Deletion Record can take the button's place before the popup shows
            ClickUntil(self.CLAIM, Confirm.OPTION_1, UI_TIMEOUT_MS, 0, UI_TIMEOUT_MS)
            self.claimed += 1
            Sleep(POPUP_READY_MS)
            closed = SendKeyUntil("Esc", self.MANAGE_SCREEN, POPUP_RETRY_MS, POPUP_ATTEMPTS)
            if not (closed and WaitSettled(self.MANAGE_SCREEN, UI_TIMEOUT_MS)):
                raise ScreenNavError("Manage Commission did not come back after claiming")

    # The game may leave a claimed commission selected, so the next one is picked by its mark in the list
    def _SelectClaimable(self) -> bool:
        if self.CLAIM_BADGE.Wait(CLAIM_BADGE_MS):
            return True
        badge = self.ROW_BADGE.Wait(50)
        if not badge:
            return False
        Click([badge[0] + Offset.CLAIM_ROW_X.Get(), badge[1] + Offset.CLAIM_ROW_Y.Get()])
        return bool(self.CLAIM_BADGE.Wait(CLAIM_BADGE_MS))
