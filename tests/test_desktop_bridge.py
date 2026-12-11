# tests/test_desktop_bridge.py
"""The desktop window's bridge to the page (api/desktop.py WindowBridge): the folder Browse dialog."""

import webview

from api import desktop
from api.desktop import WindowBridge


class FakeWindow:
    def __init__(self, answer):
        self.answer = answer
        self.asked = []

    def create_file_dialog(self, kind):
        self.asked.append(kind)
        return self.answer


def test_choose_folder_gives_the_folder_chosen(monkeypatch):
    window = FakeWindow(('D:\histograms\GoM',))
    monkeypatch.setattr(webview, 'windows', [window])
    assert WindowBridge().choose_folder() == 'D:\histograms\GoM'
    assert window.asked == [webview.FOLDER_DIALOG]


def test_choose_folder_cancelled_or_without_a_window_is_none(monkeypatch):
    monkeypatch.setattr(webview, 'windows', [FakeWindow(None)])
    assert WindowBridge().choose_folder() is None
    monkeypatch.setattr(webview, 'windows', [])
    assert WindowBridge().choose_folder() is None


class ClosingWindow:
    def __init__(self, page_answers=True):
        self.page_answers, self.asked, self.destroyed = page_answers, [], False

    def evaluate_js(self, script):
        self.asked.append(script)
        return self.page_answers

    def destroy(self):
        self.destroyed = True


def _wait_for(condition):
    import time
    for _ in range(200):
        if condition():
            return
        time.sleep(0.01)


def test_closing_asks_the_page_and_closes_only_when_it_agrees(monkeypatch):
    window = ClosingWindow()
    monkeypatch.setattr(desktop.webview, 'windows', [window])
    bridge = WindowBridge()
    assert bridge._on_closing(window) is False            # cancelled while the page is asked
    _wait_for(lambda: window.asked)
    assert '__towerClose' in window.asked[0] and not window.destroyed
    bridge.stay_open()                                    # unsaved edits kept
    assert bridge._on_closing(window) is False
    _wait_for(lambda: len(window.asked) == 2)
    bridge.close_window()                                 # the page agrees
    assert window.destroyed and bridge._on_closing(window) is True


def test_a_page_that_cant_be_asked_or_doesnt_answer_still_closes(monkeypatch):
    window = ClosingWindow(page_answers=False)   # no hook: the page didn't load
    monkeypatch.setattr(desktop.webview, 'windows', [window])
    bridge = WindowBridge()
    assert bridge._on_closing(window) is False
    _wait_for(lambda: window.destroyed)
    assert window.destroyed
    hung = WindowBridge()
    assert hung._on_closing(ClosingWindow()) is False and hung._on_closing(ClosingWindow()) is True   # second X
