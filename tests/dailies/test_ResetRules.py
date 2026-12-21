from zzz_automaton.utils.calendar.ResetRules import ResetRules


def test_DefaultRegionHasAnUtcOffset():
    assert ResetRules.DEFAULT_REGION in ResetRules.REGION_UTC_OFFSETS


def test_RegionOffsets():
    assert ResetRules.REGION_UTC_OFFSETS == {"america": -5, "europe": 1, "asia": 8}


def test_ResetIsAtFourAndWeeksStartOnMonday():
    assert ResetRules.HOUR == 4
    assert ResetRules.WEEK_START == 2
