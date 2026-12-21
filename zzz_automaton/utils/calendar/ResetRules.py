class ResetRules:
    """When this game resets. Commons' ServerTime reads these and nothing else."""

    HOUR = 4
    WEEK_START = 2  # 1 is Sunday
    DEFAULT_REGION = "europe"
    REGION_UTC_OFFSETS = {"america": -5, "europe": 1, "asia": 8}
