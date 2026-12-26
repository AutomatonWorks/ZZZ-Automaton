import glob
import os
import re

from automaton_commons.LibCommon import SendKeyUntil
from automaton_commons.screen.capture.LibScreen import AspectRatio, Position, Resolution
from automaton_commons.types.PixelDef import PixelDef
from automaton_commons.utils.login.AccountCheckCore import AccountCheckCore
from automaton_commons.utils.login.LastLogin import SavedLogin
from zzz_automaton.login.LoginManager import LoginManager
from zzz_automaton.screen.Offset import Offset
from zzz_automaton.suites.LauncherSuites import LauncherSuites
from zzz_automaton.types.LaunchOption import LaunchOption
from zzz_automaton.ui_navigation.Navigation import Back


class AccountCheck(AccountCheckCore):
    LAUNCHER = LauncherSuites
    LOGIN = LoginManager
    # Every mode that logs in: one left out can only run on whichever account is logged in, such as a queue's last alt.
    MODES = (LaunchOption.LAUNCH_LOGIN, LaunchOption.DAILIES, LaunchOption.DAILIES_ENERGY, LaunchOption.OUTPOST,
             LaunchOption.HOLLOW_ZERO, LaunchOption.EVERYTHING)
    # The text is a flat grey (102) with a black outline: keeping only that grey reads it over any scenery. A threshold
    # is the second resort, for a screen that dims the text: over bright scenery it can read wrong digits.
    # 1080p text stretched x4 or more reads wrong digits (an 8 as a 3).
    TRANSFORMS = (
        {"scale": 2, "only": (102, 6), "lang": "en-us"},
        {"scale": 3, "only": (102, 6), "lang": "en-us"},
        {"scale": 2, "only": (102, 12), "lang": "en-us"},
        {"scale": 3, "only": (102, 12), "lang": "en-us"},
        {"scale": 2, "monochrome": 100, "lang": "en-us"},
        {"scale": 3, "monochrome": 90, "lang": "en-us"},
        {"scale": 3, "monochrome": 100, "lang": "en-us"},
        {"scale": 2, "monochrome": 90, "lang": "en-us"},
    )

    # "UID: 1234567890" in the bottom right corner, up to the signal bars; it hugs the bottom edge at 16:10 too
    UID_AREA = PixelDef("", Position.R, AspectRatio.U, "AccountCheck.UID_AREA", {
        Resolution.FHD: [2390, 1054, 2532, 1078, Offset.NONE],
        Resolution.WUXGA: [2390, 1174, 2532, 1198, Offset.NONE],
        Resolution.QHD: [3214, 1406, 3403, 1438, Offset.NONE],
        Resolution.WQXGA: [3214, 1566, 3403, 1598, Offset.NONE]
    })

    SAVES = os.path.join("ZenlessZoneZero_Data", "Persistent", "LocalStorage")
    SAVE = re.compile(r"USD_(\d{8,10})\.bin")

    # Each account's save is written when it is left, so the newest one is the last account.
    @classmethod
    def GameLogin(cls) -> SavedLogin | None:
        folder = os.path.join(os.path.dirname(LauncherSuites.GameExe()), cls.SAVES)
        logins = []
        for path in glob.glob("USD_*.bin", root_dir=folder):
            match = cls.SAVE.fullmatch(path)
            if match:
                logins.append(SavedLogin(match.group(1), os.path.getmtime(os.path.join(folder, path))))
        return max(logins, key=lambda login: login.at, default=None)

    @classmethod
    def OpenQuietScreen(cls) -> bool:
        SendKeyUntil("Esc", Back.NORMAL)
        LoginManager.OpenMoreFeatures()
        return True
