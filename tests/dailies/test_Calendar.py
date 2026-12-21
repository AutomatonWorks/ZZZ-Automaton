"""The x2/x3 badges and the bounty reminder texts, both built from the downloaded event calendar."""

import json
import time

import pytest

from automaton_commons.i18n import Locale as LocaleModule
from automaton_commons.utils.calendar import Reminder as ReminderModule
from automaton_commons.utils.calendar.Reminder import Reminder
from automaton_commons.utils.storage.FileHelper import FileHelper
from zzz_automaton.i18n.Lang_en import Lang_en
from zzz_automaton.types.StageTypeDatabase import StageType
from zzz_automaton.utils.calendar.Bounty import Bounty

HOUR = 3600
DAY = 86400


def Event(eventID, startOffset, endOffset, group="bounties", multiplier=2):
    now = int(time.time())
    event = {"id": eventID, "title": "Ignored title", "post_id": "1",
             "start": {"utc": now + startOffset}, "end": {"utc": now + endOffset}}
    if group == "bounties":
        event["multiplier"] = multiplier
    return group, event


def WriteCalendar(events, patchEndOffset=30 * DAY):
    now = int(time.time())
    root = {"schema": 2, "game": "zzz", "version": "3.3", "revision": 1,
            "patch": {"start": now - (10 * DAY), "end": now + patchEndOffset}, "upcoming": None,
            "events": [], "banners": [], "store": [], "bounties": [], "battlepass": []}
    for group, event in events:
        root[group].append(event)
    with open(FileHelper.GetCalendarFileLocation(), "w", encoding="utf-8") as file:
        json.dump(root, file)


@pytest.fixture
def reminders(host, monkeypatch):
    """The reminder hosts assigned like Main.AssignHosts does."""
    monkeypatch.setattr(ReminderModule, "CONF_FILE", FileHelper.GetConfFileLocation())
    monkeypatch.setattr(ReminderModule, "BOUNTY_IDS", list(Bounty.RULES))
    monkeypatch.setattr(ReminderModule, "BOUNTY_FARMED", Bounty.FarmedToday)
    monkeypatch.setattr(LocaleModule, "Lang_en", Lang_en)
    return host


def test_NoCalendarMeansNoBadges(host):
    assert Bounty.ActiveMultipliers() == {}


def test_LiveBountiesGiveTheirMultiplier(host):
    WriteCalendar([
        Event("AdvancedBounty", -HOUR, HOUR, multiplier=3),
        Event("DataBounty", -(2 * HOUR), -HOUR),
        Event("UnknownBounty", -HOUR, HOUR),
        Event("AdvancedBounty-banner", -HOUR, HOUR, group="banners"),
    ])
    assert Bounty.ActiveMultipliers() == {"AdvancedBounty": 3}


def test_FarmingABoostedStageClearsTheBadgesForToday(host):
    WriteCalendar([Event("AdvancedBounty", -HOUR, HOUR)])
    Bounty.MarkFarmed(StageType.AREA_PATROL, 1)
    assert Bounty.ActiveMultipliers() == {}


# Advanced Bounty doubles Area Patrol only; Plating Agent Specialization is Combat Simulation (Data Bounty)
def test_AdvancedBountyLeavesPlatingAgentUnboosted(host):
    WriteCalendar([Event("AdvancedBounty", -HOUR, HOUR)])
    platingStage = 4
    active = Bounty.ActiveMultipliers()
    assert Bounty.TypeMultiplier(active, StageType.BASIC_MATERIAL) == 0
    Bounty.MarkFarmed(StageType.BASIC_MATERIAL, platingStage)
    assert Bounty.ActiveMultipliers() == {"AdvancedBounty": 2}


def test_ReminderListsLiveBountiesWithTheirOwnTexts(reminders):
    WriteCalendar([Event("DataBounty", -HOUR, HOUR), Event("AdvancedBounty", -HOUR, HOUR)])
    text = Reminder.CheckReminders()
    assert "Advanced Bounty: Area Patrol" in text
    assert "Data Bounty: Combat Simulation" in text
    assert text.index("Advanced Bounty") < text.index("Data Bounty")
    assert "Ignored title" not in text


def test_ReminderDropsBountiesOnceTodaysBonusWasFarmed(reminders):
    WriteCalendar([Event("DataBounty", -HOUR, HOUR), Event("AdvancedBounty", -HOUR, HOUR)])
    Bounty.MarkFarmed(StageType.AREA_PATROL, 1)
    assert Reminder.CheckReminders() == ""
