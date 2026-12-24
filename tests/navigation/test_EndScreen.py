import pytest

from zzz_automaton.ui_navigation import Game as module
from zzz_automaton.ui_navigation.Game import Game


@pytest.mark.parametrize(("isFollowed", "keys"), [(False, 1), (True, 0)])
def test_TheEndScreenOpensOnlyWhenTheQueueLeavesTheGame(host, monkeypatch, isFollowed, keys):
    sent, statuses = [], []
    monkeypatch.setattr(module.AccountSettings, "Read", lambda *_args: 1)
    monkeypatch.setattr(module.RemoteRuns, "IsFollowed", lambda: isFollowed)
    monkeypatch.setattr(module, "SendKey", sent.append)
    monkeypatch.setattr(module.FileHelper, "WriteEndStatus", statuses.append)
    Game.EndScreen("error")
    assert len(sent) == keys
    assert statuses == ["error"]
