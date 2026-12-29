"""PresetNotice: the card shown while the game starts for a preset run."""

from automaton_commons.gui.ConfigPayloadCore import StageIcon
from automaton_commons.gui.overlay.NoticeCard import NoticeCard, NoticeInfo
from automaton_commons.gui.overlay.OverlayNotice import OverlayNotice
from automaton_commons.i18n.Locale import Locale
from automaton_commons.remote.RemoteRuns import RemoteRuns
from automaton_commons.utils.calendar.Reminder import Reminder
from automaton_commons.utils.login.AccountSettings import AccountSettings
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.team_selection.StageTeams import StageTeams
from zzz_automaton.Constants import Coffee
from zzz_automaton.suites.EverythingSteps import EverythingSteps
from zzz_automaton.suites.OutpostSuite import OutpostSuite
from zzz_automaton.types.StageDatabase import StageDatabase
from zzz_automaton.types.StageTypeDatabase import StageTypeDatabase
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.utils.calendar.Bounty import Bounty
from zzz_automaton.utils.config.GameIni import GameIni

END_SCREENS = ("bag", "events", "characters")
SHUTDOWN_ACTION = 2


class PresetNotice:

    # everything: Hollow Zero and the outposts follow the preset run
    @classmethod
    def Show(cls, typeID: int, stageID: int, everything: bool) -> None:
        stageDB = StageDatabase.GetInstance()
        OverlayNotice.ShowCard(NoticeCard(
            title=Locale.Get("notice_card.title"),
            name=stageDB.GetNameByID(typeID, stageID),
            typeName=StageTypeDatabase.GetInstance().GetById(typeID).name,
            badge=Bounty.Badge(Bounty.StageMultiplier(Bounty.ActiveMultipliers(), typeID, stageID)),
            image=StageIcon(stageDB.GetImageByIDs(typeID, stageID)),
            portraits=cls._Portraits(typeID, stageID),
            infos=tuple(cls._Infos(everything)),
            events=Reminder.CardEvents(),
        ))

    # Empty while the account has no team set, the run skips its fights then
    @staticmethod
    def _Portraits(typeID: int, stageID: int) -> tuple[str, ...]:
        teamID = StageTeams.TeamFor(typeID, stageID)
        if teamID not in BattleMaster.PRESET_KEYS:
            return ()
        charOrder = BattleMaster.GetCallbacksFor(teamID)["charOrder"]
        return tuple(agent["image"] for agent in BattleMaster.TeamAgents(charOrder))

    @classmethod
    def _Infos(cls, everything: bool) -> list[NoticeInfo]:
        coffee = GameIni.ValidateCoffee(AccountSettings.Read("PresetModeCoffee", Coffee.SPECIAL))
        infos = [NoticeInfo(Locale.Get("notice_card.account"), AccountSettings.DisplayName(AccountSettings.GetActive())),
                 NoticeInfo(Locale.Get("notice_card.coffee"), str(coffee))]
        if everything:
            afterwards = cls._Afterwards()
            if afterwards:
                infos.append(NoticeInfo(Locale.Get("notice_card.afterwards"), ", ".join(afterwards)))
            if cls._ShutsDown():
                infos.append(NoticeInfo(Locale.Get("gui.account_settings.outpost_action.label"),
                                        Locale.Get("gui.account_settings.outpost_action.option_shutdown"), alarming=True))
        elif not RemoteRuns.IsFollowed():
            infos.append(NoticeInfo(Locale.Get("gui.account_settings.end_screen.label"), Locale.Get(
                "gui.account_settings.end_screen.option_" + END_SCREENS[Game.EndScreenChoice()])))
        return infos

    @staticmethod
    def _Afterwards() -> list[str]:
        steps = []
        if EverythingSteps.HasHollowZero():
            steps.append(Locale.Get("report.hollow_zero"))
        if EverythingSteps.HasOutposts() and BattleMaster.HasTeam(BattleMaster.PRESET):
            steps.append(Locale.Get("report.outposts"))
        return steps

    # The cases where OutpostSuite runs its end action
    @staticmethod
    def _ShutsDown() -> bool:
        if RemoteRuns.IsRemoteRun() or RemoteRuns.IsFollowed():
            return False
        return OutpostSuite.EndAction() == SHUTDOWN_ACTION
