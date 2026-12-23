import pytest

from automaton_commons.utils.diagnostics.Logger import Logger
from zzz_automaton.battle.LibBattle import LibBattle
from zzz_automaton.hollow_zero.maze.MazeBoard import MazeBoard
from zzz_automaton.hollow_zero.maze.MazeNavigation import MazeNavigation
from zzz_automaton.hollow_zero.MazeEvents import MazeEvents


@pytest.fixture
def screen(monkeypatch):
    state = {"battle": False, "icon": False, "fights": 0, "dismissed": 0}

    def Count(name):
        state[name] += 1
    monkeypatch.setattr(Logger, "Log", classmethod(lambda cls, message, level: None))
    monkeypatch.setattr(LibBattle, "IsInBattle", classmethod(lambda cls, timeout: state["battle"]))
    monkeypatch.setattr(MazeBoard.SKIP_ICON, "Wait", lambda *args: state["icon"])
    monkeypatch.setattr(MazeNavigation, "ReadCurrentBoard", classmethod(lambda cls: False))
    monkeypatch.setattr(MazeNavigation, "ReadNextMaze", classmethod(lambda cls, grid: False))
    monkeypatch.setattr(MazeNavigation, "Fight", classmethod(lambda cls: Count("fights")))
    monkeypatch.setattr(MazeEvents, "Dismiss", classmethod(lambda cls: Count("dismissed")))
    return state


def test_light_hair_in_the_portrait_does_not_hide_the_battle(screen):
    screen["battle"] = True
    screen["icon"] = True
    fought = MazeNavigation.ClassifyScreen("", False)[3]
    assert fought
    assert (screen["fights"], screen["dismissed"]) == (1, 0)


def test_board_does_not_start_a_fight(screen):
    screen["icon"] = True
    fought = MazeNavigation.ClassifyScreen("", False)[3]
    assert not fought
    assert screen["fights"] == 0
