# tests/test_desktop_bridge.py
"""The desktop window's bridge to the page (api/desktop.py WindowBridge): the folder Browse dialog."""

import webview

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
