"""Pytest bootstrap for the ZZZ tests: Qt headless, game registered."""

import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
# offscreen Qt finds no fonts by itself, and its stand-in glyphs are three times too wide
if os.name == "nt":
    os.environ.setdefault("QT_QPA_FONTDIR", os.path.join(os.environ["WINDIR"], "Fonts"))

import pytest  # noqa: E402

import zzz_automaton  # noqa: E402,F401
from automaton_commons.i18n import Locale as LocaleModule
from automaton_gui.preview.Testing import destroyLeftoverWindows, fakeDpapiOffWindows, pytest_sessionfinish, qapp
from zzz_automaton.i18n.Lang_de import Lang_de
from zzz_automaton.i18n.Lang_en import Lang_en

# Set before the tests are collected: some read texts in their parameters. English whatever the developer's conf says.
LocaleModule.Lang_en = Lang_en
LocaleModule.OtherLangs = {"de": Lang_de}
LocaleModule.Locale.Lang = classmethod(lambda cls: "en")

MAX_WORKERS = 8


@pytest.fixture(autouse=True)
def forgetBurnoutStages(tmp_path, monkeypatch):
    """Burnout comes from the data folder's calendar: every test gets an empty folder (not the developer's real
    Calendar.json) and forgets the burnout stages an earlier test read."""
    from automaton_commons.utils.storage.FileHelper import FileHelper
    from zzz_automaton.utils.battery.Burnout import Burnout

    monkeypatch.setattr(FileHelper, "dataDir", str(tmp_path))
    Burnout.ForgetCached()


@pytest.fixture
def host(tmp_path, monkeypatch):
    """The ZZZ constants assigned like Main.AssignHosts does, the data folder in tmp_path and the log silenced."""
    from automaton_commons import LibCommon
    from automaton_commons.utils.config import IniValidator as IniValidatorModule
    from automaton_commons.utils.config.SettingsCache import SettingsCache
    from automaton_commons.utils.diagnostics import DevMode
    from automaton_commons.utils.diagnostics.Logger import Logger
    from automaton_commons.utils.storage import FileHelper as FileHelperModule
    from automaton_commons.utils.storage.FileHelper import FileHelper
    from zzz_automaton import Constants
    from zzz_automaton.utils.calendar.ResetRules import ResetRules

    monkeypatch.setattr(FileHelperModule, "App", Constants.App)
    monkeypatch.setattr(FileHelperModule, "Ini", Constants.Ini)
    monkeypatch.setattr(LibCommon, "ResetRules", ResetRules)
    monkeypatch.setattr(IniValidatorModule, "ResetRules", ResetRules)
    monkeypatch.setattr(FileHelper, "dataDir", str(tmp_path))
    monkeypatch.setattr(FileHelper, "logDir", str(tmp_path / ".logs"))
    monkeypatch.setattr(DevMode, "CONF_FILE", FileHelper.GetConfFileLocation())
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level=None: None))
    SettingsCache.Invalidate()
    yield tmp_path
    SettingsCache.Invalidate()


@pytest.fixture
def stageDB(monkeypatch):
    """A fresh StageDatabase with five cards per run, wired to the ZZZ stage types."""
    from automaton_commons.types import StageDatabaseCore
    from zzz_automaton.types.StageDatabase import StageDatabase
    from zzz_automaton.types.StageTypeDatabase import StageTypeDatabase

    monkeypatch.setattr(StageDatabaseCore, "StageTypeDatabase", StageTypeDatabase)
    monkeypatch.setattr(StageDatabase, "AdjustableUnits", lambda self: 5)
    monkeypatch.setattr(StageDatabase, "_instances", {})
    return StageDatabase.GetInstance()


@pytest.fixture
def gameScreen(host, monkeypatch):
    """The game window is a picture: Show(pixels) makes a height x width x 4 (B, G, R, unused) array the client area."""
    from automaton_commons.screen.capture import LibScreen
    from automaton_commons.screen.capture.ScreenSnapshot import ScreenSnapshot
    from yorha.vision.Capture import Frame

    shown = {}

    def Capture(cls, x1, y1, x2, y2):
        full = Frame(1, shown["pixels"])
        clipped = full.Clip(x1, y1, x2, y2)
        if clipped is None:
            return Frame(1, full.pixels[:0, :0].copy(), max(int(x1), 0), max(int(y1), 0))
        return Frame(1, full.Area(*clipped).copy(), clipped[0], clipped[1])

    def ClientPos(title):
        return 0, 0, shown["pixels"].shape[1], shown["pixels"].shape[0]

    def Show(pixels):
        shown["pixels"] = pixels

    monkeypatch.setattr(LibScreen, "_GameWinTitle", lambda: "ahk_pid 1")
    monkeypatch.setattr(LibScreen, "WinGetClientPos", ClientPos)
    monkeypatch.setattr(ScreenSnapshot, "_Capture", classmethod(Capture))
    return Show


def pytest_xdist_auto_num_workers(config):
    """Whole folders run on up to 8 processes; named files stay in one, where starting workers costs more than it saves."""
    runsFolder = any(Path(argument).is_dir() for argument in config.args)
    return min(os.cpu_count() or 1, MAX_WORKERS) if runsFolder else 0
