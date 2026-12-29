"""What the card before a preset run says, from the account's settings and the calendar."""

import json
import time

import pytest

from automaton_commons.gui.menus import StageSelectCore
from automaton_commons.i18n import Locale as LocaleModule
from automaton_commons.utils.calendar import Reminder as ReminderModule
from automaton_commons.utils.config.IniFile import IniApply
from automaton_commons.utils.launch.LauncherCore import LauncherCore
from automaton_commons.utils.login.AccountSettings import AccountSettings
from automaton_commons.utils.storage.FileHelper import FileHelper
from zzz_automaton.battle.BattleMaster import BattleMaster
from zzz_automaton.battle.team_selection.StageTeams import StageTeams
from zzz_automaton.battle.teams.Team import Team
from zzz_automaton.i18n.Lang_en import Lang_en
from zzz_automaton.suites import LauncherSuites as LauncherSuitesModule
from zzz_automaton.suites import PresetNotice as PresetNoticeModule
from zzz_automaton.suites.LauncherSuites import LauncherSuites
from zzz_automaton.suites.PresetNotice import PresetNotice
from zzz_automaton.types.StageTypeDatabase import StageType, StageTypeDatabase
from zzz_automaton.utils.calendar.Bounty import Bounty

HOUR = 3600
DAY = 86400
WITH_TEAM = {BattleMaster.DEFAULT_TEAM_KEY: str(Team.MIYABI), BattleMaster.PRESET_KEYS[Team.MIYABI]: "1"}


@pytest.fixture
def settings(host, stageDB, monkeypatch):
    """The active account's settings, a dict to fill; the pictures resolve to their names."""
    values = {"AccountName": "Main"}
    monkeypatch.setattr(AccountSettings, "Read",
                        staticmethod(lambda key, default="", account="": values.get(key, default)))
    monkeypatch.setattr(AccountSettings, "GetActive", staticmethod(lambda: 0))
    monkeypatch.setattr(LocaleModule, "Lang_en", Lang_en)
    monkeypatch.setattr(ReminderModule, "CONF_FILE", FileHelper.GetConfFileLocation())
    monkeypatch.setattr(ReminderModule, "BOUNTY_IDS", list(Bounty.RULES))
    monkeypatch.setattr(ReminderModule, "BOUNTY_FARMED", lambda: False)
    monkeypatch.setattr(PresetNoticeModule, "StageIcon", lambda name: name)
    monkeypatch.setattr(PresetNoticeModule.RemoteRuns, "IsRemoteRun", lambda: False)
    monkeypatch.setattr(PresetNoticeModule.RemoteRuns, "IsFollowed", lambda: False)
    monkeypatch.setattr(StageTeams, "TeamFor", classmethod(lambda cls, typeID, stageID: Team.MIYABI))
    return values


def Shown(monkeypatch, everything=False, typeID=StageType.AREA_PATROL):
    cards = []
    monkeypatch.setattr(PresetNoticeModule.OverlayNotice, "ShowCard", cards.append)
    PresetNotice.Show(typeID, 1, everything)
    return cards[0]


def Infos(card):
    return [(info.label, info.value) for info in card.infos]


def WriteBounties(*bounties):
    now = int(time.time())
    root = {"schema": 2, "game": "zzz", "version": "3.3", "revision": 1,
            "patch": {"start": now - (10 * DAY), "end": now + (30 * DAY)}, "upcoming": None, "events": [], "banners": [],
            "store": [], "battlepass": [], "bounties": [
                {"id": name, "multiplier": multiplier, "start": {"utc": now - HOUR}, "end": {"utc": now + left}}
                for name, multiplier, left in bounties]}
    with open(FileHelper.GetCalendarFileLocation(), "w", encoding="utf-8") as file:
        json.dump(root, file)


def test_TheCardNamesTheStageItsTeamAndTheEndScreen(settings, monkeypatch):
    settings.update({"PresetModeCoffee": "60", "end_screen": "0"})
    card = Shown(monkeypatch)
    assert (card.name, card.typeName, card.badge, card.image) == ("Monster and Weirdo", "Area Patrol", "", "Discs-001")
    assert len(card.portraits) == len(BattleMaster.GetCallbacksFor(Team.MIYABI)["charOrder"])
    assert Infos(card) == [("Account", "Main"), ("Coffee", "60"), ("End screen", "Bag")]
    assert card.events == ()


def test_OnlyABoostedStageHasTheTagButEveryEventIsListed(settings, monkeypatch):
    WriteBounties(("DataBounty", 3, (5 * DAY) + 60), ("AdvancedBounty", 2, (2 * HOUR) + 60))
    card = Shown(monkeypatch)
    assert card.badge == "x2"
    assert [(event.text, event.badge, event.ends) for event in card.events] == [
        ("Advanced Bounty: Area Patrol", "x2", "ends in 2 hours"),
        ("Data Bounty: Combat Simulation", "x3", "ends in 5 days")]
    assert Shown(monkeypatch, typeID=StageType.AGENT_SKILL).badge == "x3"


def test_AnAccountWithoutATeamHasNoPortraits(settings, monkeypatch):
    monkeypatch.setattr(StageTeams, "TeamFor", classmethod(lambda cls, typeID, stageID: 0))
    assert Shown(monkeypatch).portraits == ()


def test_AFollowedRunHasNoEndScreen(settings, monkeypatch):
    monkeypatch.setattr(PresetNoticeModule.RemoteRuns, "IsFollowed", lambda: True)
    assert "End screen" not in dict(Infos(Shown(monkeypatch)))


@pytest.mark.parametrize(("changes", "afterwards"), [
    ({}, [("Afterwards", "Hollow Zero, Outposts")]),
    ({"HollowZeroEnabled": "0"}, [("Afterwards", "Outposts")]),
    ({"OutpostsEnabled": "0"}, [("Afterwards", "Hollow Zero")]),
    ({BattleMaster.DEFAULT_TEAM_KEY: "0"}, [("Afterwards", "Hollow Zero")]),
    ({"HollowZeroEnabled": "0", "OutpostsEnabled": "0"}, [])])
def test_EverythingSaysWhatComesAfterwards(settings, monkeypatch, changes, afterwards):
    settings.update(WITH_TEAM | changes)
    assert Infos(Shown(monkeypatch, everything=True))[2:] == afterwards


@pytest.mark.parametrize(("isRemote", "isFollowed", "locksWeekly", "warns"), [
    (False, False, False, True), (True, False, False, False), (False, True, False, False), (False, False, True, False)])
def test_AShutdownIsAnnouncedOnlyWhenItWillHappen(settings, monkeypatch, isRemote, isFollowed, locksWeekly, warns):
    settings.update({"OutpostEndAction": "2", "OutpostLockWeekly": str(int(locksWeekly))})
    monkeypatch.setattr(PresetNoticeModule.RemoteRuns, "IsRemoteRun", lambda: isRemote)
    monkeypatch.setattr(PresetNoticeModule.RemoteRuns, "IsFollowed", lambda: isFollowed)
    alarming = [info.value for info in Shown(monkeypatch, everything=True).infos if info.alarming]
    assert alarming == (["Shutdown computer"] if warns else [])


def test_TurnedOffCommissionsStillShutDown(settings, monkeypatch):
    settings.update({"OutpostEndAction": "2", "OutpostsEnabled": "0"})
    assert any(info.alarming for info in Shown(monkeypatch, everything=True).infos)


def test_TheCardOfTheNextAccountIsReadFromItsOwnSettings(host, stageDB, monkeypatch):
    cards = []
    monkeypatch.setattr(LocaleModule, "Lang_en", Lang_en)
    monkeypatch.setattr(StageSelectCore, "StageDatabase", type(stageDB))
    monkeypatch.setattr(StageSelectCore, "StageTypeDatabase", StageTypeDatabase)
    monkeypatch.setattr(PresetNoticeModule, "StageIcon", lambda name: name)
    monkeypatch.setattr(PresetNoticeModule.Reminder, "CardEvents", lambda: ())
    monkeypatch.setattr(PresetNoticeModule.OverlayNotice, "ShowCard", cards.append)
    accounts = {0: ("Main", StageType.AGENT_SKILL, "60", Team.MIYABI, "0"),
                1: ("Alt", StageType.AREA_PATROL, "80", Team.YSG, "2")}
    for slot, (name, typeID, coffee, team, action) in accounts.items():
        values = {"AccountName": name, "PresetModeStageTypeID": typeID, "PresetModeStageID": 1, "PresetModeCoffee": coffee,
                  BattleMaster.DEFAULT_TEAM_KEY: team, BattleMaster.PRESET_KEYS[team]: 1, "OutpostEndAction": action}
        IniApply(FileHelper.GetAccountFileLocation(), {(f"Account{slot}", key): str(value) for key, value in values.items()})
    assert AccountSettings.GetActive() == 0
    with AccountSettings.ReadingAs(1):
        LauncherSuites.ShowPresetCard()
    card = cards[0]
    assert card.name == "Monster and Weirdo"
    assert card.portraits == tuple(
        agent["image"] for agent in BattleMaster.TeamAgents(BattleMaster.GetCallbacksFor(Team.YSG)["charOrder"]))
    assert Infos(card) == [("Account", "Alt"), ("Coffee", "80"), ("Afterwards", "Hollow Zero, Outposts"),
                           ("After Outposts", "Shutdown computer")]


# An all accounts run has shown it before the login.
@pytest.mark.parametrize(("isAllAccounts", "shown"), [(False, 1), (True, 0)])
def test_ARunOnSeveralAccountsShowsNoSecondCard(stageDB, monkeypatch, isAllAccounts, shown):
    cards = []
    monkeypatch.setattr(LauncherCore, "accountVerified", isAllAccounts)
    monkeypatch.setattr(LauncherSuitesModule, "PresetStageIDs", lambda: [1, 1])
    monkeypatch.setattr(PresetNotice, "Show", lambda *args, **kwargs: cards.append(args))
    monkeypatch.setattr(LauncherSuites, "EnterGameOrEnd", classmethod(lambda cls: False))
    LauncherSuites.PlayGameDailiesEnergyPreset()
    assert len(cards) == shown
