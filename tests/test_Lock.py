"""LockTest.ahk2: the game's lock table. The reset rules and the Locks.json state are tested in commons."""

import json

from automaton_commons.utils.locks.LockCore import LockDef
from zzz_automaton.utils.locks.Lock import Lock


def test_GameDeclaresItsLocks():
    assert [lockDef.id for lockDef in Lock.DEFINITIONS] == [
        "NewPatchBP", "Dailies", "RiduWeekly", "SuibianTemple", "Bounty", "HollowZero", "Outposts"]
    assert [Lock.Def_(lockDef.id).reset for lockDef in Lock.DEFINITIONS] == [
        LockDef.DAILY, LockDef.DAILY, LockDef.DAILY, LockDef.COOLDOWN, LockDef.DAILY, LockDef.WEEKLY, LockDef.WEEKLY]
    assert Lock.Def_(Lock.TEMPLE).cooldownHours == 20
    assert [lockDef.id for lockDef in Lock.DEFINITIONS if lockDef.internal] == [Lock.NEW_PATCH_BP, Lock.BOUNTY]
    assert all((not lockDef.HasQuota()) for lockDef in Lock.DEFINITIONS)


def test_CatalogJsonCarriesEveryDefinitionsFields():
    catalog = json.loads(json.dumps(Lock.CatalogJson()))
    assert [entry["id"] for entry in catalog] == [lockDef.id for lockDef in Lock.DEFINITIONS]
    temple = next(entry for entry in catalog if entry["id"] == Lock.TEMPLE)
    assert temple == {"id": "SuibianTemple", "reset": "cooldown", "cooldown_hours": 20, "quota": None,
                      "internal": False, "group": "", "parent": ""}
    bounty = next(entry for entry in catalog if entry["id"] == Lock.BOUNTY)
    assert (bounty["reset"], bounty["internal"]) == ("daily", True)
