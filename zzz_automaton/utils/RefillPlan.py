# Battery refill budget: how much Backup Battery Charge (BBC, 1 battery each) and how many Ether
# Batteries (EB, 60 each) a run may restore. The stage picker's refill modal sets it (the plan math
# is the GUI's Energy.PlanRefill); the restore dialog spends it as the game asks, BBC before EB.
# Polychromes are never part of a budget.

ETHER_BATTERY_CHARGE = 60


class RefillBudget:
    """What a run may still restore; spent as the restore dialog asks for it, BBC before EB."""

    def __init__(self, bbc: int = 0, eb: int = 0) -> None:
        self.bbc = max(0, int(bbc))
        self.eb = max(0, int(eb))

    def IsEmpty(self) -> bool:
        return (self.bbc == 0) and (self.eb == 0)

    def NextItem(self, ownedBbc: int, ownedEb: int) -> str:
        """"bbc", "eb" or "" (nothing left to restore with): BBC first while both budget and stock last."""
        if (self.bbc > 0) and (ownedBbc > 0):
            return "bbc"
        if (self.eb > 0) and (ownedEb > 0):
            return "eb"
        return ""

    def Take(self, item: str, proposed: int) -> int:
        """Spends up to `proposed` of item (the game's preselected quantity) and returns how many to use."""
        left = self.bbc if (item == "bbc") else self.eb
        use = min(left, max(0, proposed))
        if item == "bbc":
            self.bbc -= use
        else:
            self.eb -= use
        return use

    def Refund(self, item: str, count: int) -> None:
        """Gives back what Take reserved when the restore did not go through."""
        if item == "bbc":
            self.bbc += count
        else:
            self.eb += count

    def __repr__(self) -> str:
        return f"RefillBudget(bbc={self.bbc}, eb={self.eb})"
