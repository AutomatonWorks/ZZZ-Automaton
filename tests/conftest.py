"""Pytest bootstrap for the ZZZ tests: Qt headless, game registered."""

import os
import sys

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest  # noqa: E402

import zzz_automaton  # noqa: E402,F401

from automaton_gui.Testing import destroyLeftoverWindows, pytest_sessionfinish, qapp  # noqa: E402,F401

_FAKE_DPAPI = b"fake-dpapi:"


@pytest.fixture(autouse=True)
def fakeDpapiOffWindows(monkeypatch):
    """DPAPI only exists on Windows: elsewhere (the Linux CI) a reversible stand-in that also refuses foreign blobs."""
    if sys.platform == "win32":
        return
    from automaton_gui import Secrets

    def Decrypt(data: bytes):
        if not data.startswith(_FAKE_DPAPI):
            return None
        return data[len(_FAKE_DPAPI):]

    monkeypatch.setattr(Secrets, "_Encrypt", lambda data: _FAKE_DPAPI + data)
    monkeypatch.setattr(Secrets, "_Decrypt", Decrypt)


@pytest.fixture
def host(tmp_path, monkeypatch):
    """The ZZZ constants assigned like Main.AssignHosts does, the data folder in tmp_path and the log silenced."""
    from automaton_commons import LibCommon
    from automaton_commons.utils import DevMode, FileHelper as FileHelperModule, IniValidator as IniValidatorModule
    from automaton_commons.utils.FileHelper import FileHelper
    from automaton_commons.utils.Logger import Logger
    from automaton_commons.utils.SettingsCache import SettingsCache
    from zzz_automaton import Constants
    from zzz_automaton.utils.ResetRules import ResetRules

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
    monkeypatch.setattr(StageDatabase, "_instance", None)
    return StageDatabase.GetInstance()


@pytest.fixture
def utcLocal(monkeypatch):
    """Local time is UTC, so the reset math does not depend on the machine's time zone."""
    from automaton_commons.LibCommon import ServerTime

    monkeypatch.setattr(ServerTime, "_LocalToUtc", staticmethod(lambda stamp: stamp))
    monkeypatch.setattr(ServerTime, "_UtcToLocal", staticmethod(lambda stamp: stamp))


@pytest.fixture
def gameScreen(host, monkeypatch):
    """The game window is a picture: Show(pixels) makes a height x width x 4 (B, G, R, unused) array the client area."""
    from automaton_commons.screen import LibScreen
    from automaton_commons.screen.ScreenSnapshot import Frame, ScreenSnapshot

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
