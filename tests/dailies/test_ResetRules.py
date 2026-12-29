from zzz_automaton.utils.calendar.ResetRules import ResetRules


def test_DefaultRegionHasAnUtcOffset():
    assert ResetRules.DEFAULT_REGION in ResetRules.REGION_UTC_OFFSETS
