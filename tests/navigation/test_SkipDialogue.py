from unittest.mock import Mock, call

from zzz_automaton.ui_navigation import Game as gameModule
from zzz_automaton.ui_navigation.Game import Game
from zzz_automaton.ui_navigation.Navigation import Confirm


def test_MenuSkipFollowsMovingButtonAndStopsAfterConfirmation(monkeypatch):
    click = Mock()
    monkeypatch.setattr(gameModule, "Click", click)
    menu, skip, confirm = Game.Dialogue.MENU, Game.Dialogue.SKIP, Confirm.OPTIONS_2
    monkeypatch.setattr(menu, "Wait", Mock(return_value=True))
    monkeypatch.setattr(skip, "Wait", Mock(side_effect=[False, True]))
    monkeypatch.setattr(confirm, "Wait", Mock(side_effect=[False, True, True, True, False]))
    monkeypatch.setattr(menu, "ResolveClick", Mock(return_value=[10, 20]))
    monkeypatch.setattr(skip, "ResolveClick", Mock(side_effect=[[30, 40], [35, 45]]))
    monkeypatch.setattr(confirm, "ResolveClick", Mock(side_effect=[[50, 60], [52, 62]]))

    Game.SkipDialogue()
    assert click.call_args_list == [
        call(coords, speed=0, postDelay=0)
        for coords in ([10, 20], [30, 40], [35, 45], [50, 60], [52, 62])
    ]
