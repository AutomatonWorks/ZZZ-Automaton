from zzz_automaton.utils.battery.RefillPlan import RefillBudget


def test_BudgetSpendsBackupChargeBeforeEtherBatteries():
    budget = RefillBudget(4, 2)
    assert budget.NextItem(79, 323) == "bbc"
    assert budget.Take("bbc", 30) == 4
    assert budget.NextItem(75, 323) == "eb"
    assert budget.Take("eb", 1) == 1
    assert budget.Take("eb", 2) == 1
    assert budget.IsEmpty()
    assert budget.NextItem(75, 321) == ""


def test_BudgetSkipsAnItemYouDoNotOwn():
    assert RefillBudget(10, 1).NextItem(0, 5) == "eb"
    assert RefillBudget(10, 0).NextItem(0, 5) == ""


def test_RefundGivesBackWhatARestoreDidNotUse():
    budget = RefillBudget(0, 3)
    budget.Refund("eb", budget.Take("eb", 2))
    assert (budget.bbc, budget.eb) == (0, 3)
