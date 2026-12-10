from pathlib import Path

from automaton_commons.tools.StopPointAudit import Findings

SRC = Path(__file__).resolve().parents[1] / "zzz_automaton"
NOT_THE_MACRO = {
    "hollow_zero/MazeCombat.py:Unstuck": "pure computation",
}


def test_EveryPollingLoopReachesAStopPoint():
    assert Findings(SRC, NOT_THE_MACRO) == []
