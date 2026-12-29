"""EverythingSteps: which parts of "Do everything" the active account wants. Started by hand they always run."""

from automaton_commons.utils.config.IniValidator import IniValidator
from automaton_commons.utils.login.AccountSettings import AccountSettings


class EverythingSteps:
    @staticmethod
    def HasHollowZero() -> bool:
        return bool(IniValidator.ValidateBool(AccountSettings.Read("HollowZeroEnabled", 1)))

    @staticmethod
    def HasOutposts() -> bool:
        return bool(IniValidator.ValidateBool(AccountSettings.Read("OutpostsEnabled", 1)))
