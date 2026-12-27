"""The Ridu weekly is only done, and locked, when its screen opened."""

import pytest

from zzz_automaton.dailies import RiduWeekly as module
from zzz_automaton.dailies.RiduWeekly import RiduWeekly
from zzz_automaton.utils.reporting.Report import Report


@pytest.mark.parametrize(("opens", "report", "locks"), [
    (True, [("done", Report.RIDU)], [module.Lock.RIDU_WEEKLY]),
    (False, [("failed", Report.RIDU, Report.RIDU_NOT_OPENED)], []),
])
def test_AScreenThatDidNotOpenIsNotLocked(host, monkeypatch, opens, report, locks):
    reported, locked = [], []
    for name in ("Click", "Sleep", "BackToScreen"):
        monkeypatch.setattr(module, name, lambda *_args: None)
    monkeypatch.setattr(RiduWeekly.EXCLAMATION, "Wait", lambda *_args: True)
    monkeypatch.setattr(RiduWeekly.SCREEN, "Wait", lambda *_args: opens)
    monkeypatch.setattr(RiduWeekly.GREEN_TILE, "Wait", lambda *_args: False)
    monkeypatch.setattr(module.DryRun, "Skip", lambda *_args: False)
    monkeypatch.setattr(module.Lock, "UpdateLock", locked.append)
    monkeypatch.setattr(module.GlobalReport, "AddItem", lambda *item: reported.append(item))
    RiduWeekly.ClaimRiduWeekly()
    assert reported == report
    assert locked == locks
