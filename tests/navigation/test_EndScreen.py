import pytest

from automaton_commons.utils.launch import GameCore as CoreModule
from zzz_automaton.ui_navigation import Game as module
from zzz_automaton.ui_navigation.Game import Game


@pytest.mark.parametrize(("isFollowed", "setting", "keys"), [
    (False, 0, ["bag"]), (False, 1, ["events"]), (False, 2, ["characters"]), (True, 1, [])])
def test_TheEndScreenOpensOnlyWhenTheQueueLeavesTheGame(host, monkeypatch, isFollowed, setting, keys):
    sent, statuses = [], []
    monkeypatch.setattr(module, "Key", type("Key", (), {"Bag": "bag", "Events": "events", "Characters": "characters"}))
    monkeypatch.setattr(module.AccountSettings, "Read", lambda *_args: setting)
    monkeypatch.setattr(module, "SendKey", sent.append)
    monkeypatch.setattr(CoreModule.RemoteRuns, "IsFollowed", lambda: isFollowed)
    monkeypatch.setattr(CoreModule.FileHelper, "WriteEndStatus", statuses.append)
    Game.EndScreen("error")
    assert sent == keys
    assert statuses == ["error"]
