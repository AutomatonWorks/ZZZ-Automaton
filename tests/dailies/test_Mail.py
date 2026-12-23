import pytest

from zzz_automaton.dailies import Mail as module
from zzz_automaton.dailies.Mail import Mail
from zzz_automaton.utils.reporting.Report import Report


class FakeGame:
    """Ignores the first `deafPresses` presses of the wheel key, as the game does right after a menu."""

    def __init__(self, deafPresses: int, newMail: bool) -> None:
        self.deafPresses = deafPresses
        self.newMail = newMail
        self.presses = 0
        self.held = False
        self.clicks = []
        self.report = []

    def Send(self, keys: str) -> None:
        self.held = keys.endswith(" down}")
        self.presses += self.held

    def WheelOpen(self, *_) -> bool:
        return self.held and (self.presses > self.deafPresses)

    def NoMailIcon(self, *_) -> bool:
        return self.WheelOpen() and (not self.newMail)

    def Click(self, target, *_) -> None:
        self.clicks.append((target, self.WheelOpen()))


@pytest.fixture
def play(host, monkeypatch):
    def Play(deafPresses: int, newMail: bool, claimAll: bool = True, mailStaysClosed: bool = False) -> FakeGame:
        game = FakeGame(deafPresses, newMail)
        # the first look is for the HUD the mail starts from, a later one for the HUD still being there
        looks = iter([True])
        monkeypatch.setattr(module, "IsInScreen", lambda *args: next(looks, mailStaysClosed))
        monkeypatch.setattr(module, "BackToScreen", lambda *args: True)
        monkeypatch.setattr(module, "Sleep", lambda ms: None)
        monkeypatch.setattr(module, "Send", game.Send)
        monkeypatch.setattr(module, "Click", game.Click)
        monkeypatch.setattr(module.DryRun, "Skip", lambda *args: False)
        monkeypatch.setattr(module.GlobalReport, "AddItem", lambda *item: game.report.append(item))
        monkeypatch.setattr(Mail.WHEEL_OPEN, "Wait", game.WheelOpen)
        monkeypatch.setattr(Mail.TAB_WHEEL, "Wait", game.NoMailIcon)
        monkeypatch.setattr(Mail.CLAIM_ALL, "Wait", lambda *args: claimAll)
        Mail.ClaimAllMail()
        assert not game.held
        return game

    return Play


@pytest.mark.parametrize("deafPresses", [0, 1, 3])
def test_NewMailIsClaimedOnceTheWheelOpens(play, deafPresses):
    game = play(deafPresses, newMail=True)
    assert game.presses == deafPresses + 1
    assert game.clicks == [(Mail.TAB_WHEEL, True), (Mail.CLAIM_ALL, False)]
    assert game.report == [("done", Report.EMAIL)]


@pytest.mark.parametrize("deafPresses", [0, 1])
def test_NoNewMailClicksNothing(play, deafPresses):
    game = play(deafPresses, newMail=False)
    assert game.clicks == []
    assert game.report == [("nothing", Report.EMAIL, Report.NOTHING_TO_CLAIM)]


@pytest.mark.parametrize(("mailStaysClosed", "reported"), [
    (True, ("failed", Report.EMAIL, Report.MAIL_NOT_OPENED)),
    (False, ("nothing", Report.EMAIL, Report.NOTHING_TO_CLAIM)),
])
def test_AMailScreenThatNeverOpensIsNotAnEmptyOne(play, mailStaysClosed, reported):
    game = play(0, newMail=True, claimAll=False, mailStaysClosed=mailStaysClosed)
    assert game.report == [reported]


def test_AWheelThatNeverOpensIsReportedAndNothingIsClicked(play):
    game = play(99, newMail=True)
    assert game.presses == module.WHEEL_ATTEMPTS
    assert game.clicks == []
    assert game.report == [("failed", Report.EMAIL, Report.WHEEL_NOT_OPENED)]
