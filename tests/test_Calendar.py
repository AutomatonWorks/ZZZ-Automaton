"""The x2/x3 badges and the pre-combat reminder, both built from the downloaded event calendar."""

import json
import time

import pytest

from automaton_commons.i18n import Locale as LocaleModule
from automaton_commons.utils import Reminder as ReminderModule
from automaton_commons.utils.FileHelper import FileHelper
from automaton_commons.utils.IniFile import IniWrite
from automaton_commons.utils.Reminder import Reminder
from zzz_automaton.i18n.Lang_en import Lang_en
from zzz_automaton.types.StageTypeDatabase import StageType
from zzz_automaton.utils.Bounty import Bounty

HOUR = 3600
DAY = 86400


def Event(eventID, startOffset, endOffset, kind="bounty", multiplier=2):
    now = int(time.time())
    event = {"id": eventID, "kind": kind, "title": "Ignored title", "post_id": "1",
             "start": {"utc": now + startOffset}, "end": {"utc": now + endOffset}}
    if kind == "bounty":
        event["multiplier"] = multiplier
    return event


def WriteCalendar(events, patchEndOffset=30 * DAY):
    now = int(time.time())
    root = {"schema": 1, "game": "zzz", "version": "3.3", "revision": 1,
            "patch": {"start": now - (10 * DAY), "end": now + patchEndOffset}, "upcoming": None, "events": events}
    with open(FileHelper.GetCalendarFileLocation(), "w", encoding="utf-8") as file:
        json.dump(root, file)


@pytest.fixture
def reminders(host, monkeypatch):
    """The reminder hosts assigned like Main.AssignHosts does."""
    monkeypatch.setattr(ReminderModule, "CONF_FILE", FileHelper.GetConfFileLocation())
    monkeypatch.setattr(ReminderModule, "BOUNTY_IDS", list(Bounty.RULES))
    monkeypatch.setattr(LocaleModule, "Lang_en", Lang_en)
    return host


def test_NoCalendarMeansNoBadges(host):
    assert Bounty.ActiveMultipliers() == {}


def test_LiveBountiesGiveTheirMultiplier(host):
    WriteCalendar([
        Event("AdvancedBounty", -HOUR, HOUR, multiplier=3),
        Event("DataBounty", -(2 * HOUR), -HOUR),
        Event("UnknownBounty", -HOUR, HOUR),
        Event("AdvancedBounty-banner", -HOUR, HOUR, kind="banner"),
    ])
    assert Bounty.ActiveMultipliers() == {"AdvancedBounty": 3}


def test_FarmingABoostedStageClearsTheBadgesForToday(host):
    WriteCalendar([Event("AdvancedBounty", -HOUR, HOUR)])
    Bounty.MarkFarmed(StageType.AREA_PATROL, 1)
    assert Bounty.ActiveMultipliers() == {}


def test_ReminderListsLiveBountiesWithTheirOwnTexts(reminders):
    WriteCalendar([Event("DataBounty", -HOUR, HOUR), Event("AdvancedBounty", -HOUR, HOUR)])
    text = Reminder.CheckReminders()
    assert "Advanced Bounty: Area Patrol" in text
    assert "Data Bounty: Combat Simulation" in text
    assert text.index("Advanced Bounty") < text.index("Data Bounty")
    assert "Ignored title" not in text


def test_ReminderWarnsTheDayAfterThePatchEnds(reminders):
    WriteCalendar([], patchEndOffset=-(DAY + HOUR))
    assert "New patch out" in Reminder.CheckReminders()


def test_NothingToRemindIsAnEmptyText(reminders):
    WriteCalendar([Event("DataBounty", -(2 * HOUR), -HOUR)])
    assert Reminder.CheckReminders() == ""


def test_ReminderOffShowsNothing(reminders):
    IniWrite(0, FileHelper.GetConfFileLocation(), "EventReminders", "pre_combat_reminder")
    WriteCalendar([Event("DataBounty", -HOUR, HOUR)])
    assert Reminder.CheckReminders() == ""
