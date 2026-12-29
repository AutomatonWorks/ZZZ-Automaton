from zzz_automaton.login.AccountCheck import AccountCheck
from zzz_automaton.types.LaunchOption import LaunchOption


def test_AccountLaunchesAreOfferedForEveryModeThatLogsIn():
    assert set(AccountCheck.Adapter().modes) == set(LaunchOption.BUTTONS) - {LaunchOption.LAUNCH, LaunchOption.EVERYTHING_ALL}
