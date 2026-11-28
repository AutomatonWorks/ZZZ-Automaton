"""LockTest.ahk2: the game's lock table. The reset rules and the Locks.json state are tested in commons."""

import json

from automaton_commons.utils.LockCore import LockDef
from zzz_automaton.utils.Lock import Lock


def test_GameDeclaresItsLocks():
    for id_ in [Lock.DAILIES, Lock.RIDU_WEEKLY, Lock.TEMPLE, Lock.BOUNTY, Lock.HOLLOW_ZERO, Lock.OUTPOSTS]:
        assert Lock.Def_(id_).id == id_
    assert Lock.Def_(Lock.TEMPLE).reset == LockDef.COOLDOWN
    assert Lock.Def_(Lock.TEMPLE).cooldownHours == 20
    assert Lock.Def_(Lock.HOLLOW_ZERO).reset == LockDef.WEEKLY
    assert len(json.loads(json.dumps(Lock.CatalogJson()))) == len(Lock.DEFINITIONS)
