import os

from zzz_automaton.login.AccountCheck import AccountCheck
from zzz_automaton.suites.LauncherSuites import LauncherSuites


def test_TheNewestAccountSaveIsTheLastAccount(tmp_path, monkeypatch):
    monkeypatch.setattr(LauncherSuites, "GameExe", classmethod(lambda cls: str(tmp_path / "ZenlessZoneZero.exe")))
    assert AccountCheck.GameLogin() is None
    folder = tmp_path / AccountCheck.SAVES
    folder.mkdir(parents=True)
    for name, at in (("USD_1500000001.bin", 100), ("USD_1500000002.bin", 200), ("USD_0.bin", 300), ("GENERAL_DATA.bin", 400)):
        (folder / name).write_bytes(b"")
        os.utime(folder / name, (at, at))
    login = AccountCheck.GameLogin()
    assert (login.uid, login.at) == ("1500000002", 200)
