import pytest

from zzz_automaton.dailies import Mail as module
from zzz_automaton.dailies.Mail import Mail
from zzz_automaton.utils.reporting.Report import Report


class FakeGame:
    """Ignores the first `deafPresses` presses of the wheel key, as the game does right after a menu."""

    def __init__(self, deafPresses: int, newMail: bool, missedClicks: int = 0) -> None:
        self.deafPresses = deafPresses
        self.missedClicks = missedClicks
        self.mailOpen = False
        self.heldUntilGone = []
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
        self.mailOpen = self.mailOpen or (len(self.clicks) > self.missedClicks)

    def WheelGone(self, *_) -> bool:
        self.heldUntilGone.append(self.held)
        return self.mailOpen


@pytest.fixture
def play(host, monkeypatch):
    def Play(deafPresses: int, newMail: bool, claimAll: bool = True, missedClicks: int = 0) -> FakeGame:
        game = FakeGame(deafPresses, newMail, missedClicks)
        monkeypatch.setattr(module, "IsInScreen", lambda *args: not game.mailOpen)
        monkeypatch.setattr(module, "WaitGone", game.WheelGone)
        monkeypatch.setattr(module, "BackToScreen", lambda *args: True)
        monkeypatch.setattr(module, "Sleep", lambda ms: None)
        monkeypatch.setattr(module, "Send", game.Send)
        monkeypatch.setattr(module, "Click", game.Click)
        monkeypatch.setattr(module.DryRun, "Skip", lambda *args: False)
        monkeypatch.setattr(module.GlobalReport, "AddItem", lambda *item: game.report.append(item))
        monkeypatch.setattr(Mail.WHEEL_OPEN, "Wait", game.WheelOpen)
        monkeypatch.setattr(Mail.TAB_WHEEL, "Wait", game.NoMailIcon)
        monkeypatch.setattr(Mail.CLAIM_ALL, "Wait", lambda *args: claimAll and game.mailOpen)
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


@pytest.mark.parametrize("missedClicks", [1, 2])
def test_AMissedClickIsRepeatedOnTheOpenWheel(play, missedClicks):
    game = play(0, newMail=True, missedClicks=missedClicks)
    assert game.presses == 1
    assert game.clicks == ([(Mail.TAB_WHEEL, True)] * (missedClicks + 1)) + [(Mail.CLAIM_ALL, False)]
    assert game.heldUntilGone == [True] * (missedClicks + 1)
    assert game.report == [("done", Report.EMAIL)]


def test_AWheelThatTakesNoClicksIsOpenedAgain(play):
    game = play(0, newMail=True, missedClicks=module.ICON_CLICKS)
    assert game.presses == 2
    assert game.report == [("done", Report.EMAIL)]


def test_AMailScreenThatNeverOpensIsReportedOnce(play):
    game = play(0, newMail=True, missedClicks=99)
    assert game.presses == module.MAIL_ATTEMPTS
    assert game.clicks == [(Mail.TAB_WHEEL, True)] * (module.MAIL_ATTEMPTS * module.ICON_CLICKS)
    assert game.report == [("failed", Report.EMAIL, Report.MAIL_NOT_OPENED)]


def test_AnOpenMailScreenWithoutClaimAllHasNothingToClaim(play):
    game = play(0, newMail=True, claimAll=False)
    assert game.report == [("nothing", Report.EMAIL, Report.NOTHING_TO_CLAIM)]


def test_AWheelThatNeverOpensIsReportedAndNothingIsClicked(play):
    game = play(99, newMail=True)
    assert game.presses == module.WHEEL_ATTEMPTS
    assert game.clicks == []
    assert game.report == [("failed", Report.EMAIL, Report.WHEEL_NOT_OPENED)]


def test_WithoutTheCityTheMailIsReportedAsFailed(host, monkeypatch):
    report = []
    monkeypatch.setattr(module, "IsInScreen", lambda *args: False)
    monkeypatch.setattr(module.GlobalReport, "AddItem", lambda *item: report.append(item))
    Mail.ClaimAllMail()
    assert report == [("failed", Report.EMAIL, Report.CITY_NOT_SHOWN)]
