from datetime import datetime

import pytest

from automaton_commons.LibCommon import ServerTime
from automaton_commons.utils.login.AccountSettings import AccountSettings


def _Local(utc):
    return datetime.fromisoformat(utc).astimezone().strftime("%Y%m%d%H%M%S")


@pytest.mark.parametrize(("region", "daily", "weekly"), [
    ("america", "2026-12-30T09:00Z", "2027-01-04T09:00Z"),
    ("europe", "2026-12-30T03:00Z", "2027-01-04T03:00Z"),
    ("asia", "2026-12-29T20:00Z", "2027-01-03T20:00Z"),
    (None, "2026-12-30T03:00Z", "2027-01-04T03:00Z"),  # no region saved
])
def test_ResetsAtFourServerTimeAndWeeklyOnMonday(host, monkeypatch, region, daily, weekly):
    monkeypatch.setattr(AccountSettings, "Read", staticmethod(lambda key, default, account: region or default))
    now = _Local("2026-12-29T12:00Z")
    assert ServerTime.NextReset(now) == _Local(daily)
    assert ServerTime.NextWeeklyReset(now) == _Local(weekly)
