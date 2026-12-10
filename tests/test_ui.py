import os
os.environ.setdefault("QT_QPA_PLATFORM","offscreen")
from PySide6.QtWidgets import QApplication
from airmouse.app import Window, STEPS


def test_first_run_tutorial_and_desktop_gate(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    app = QApplication.instance() or QApplication([])
    window = Window()
    assert window.tabs.currentIndex() == 1
    assert not window.desktop.isChecked()
    window.desktop.setChecked(True)
    assert not window.desktop.isChecked()
    for _ in STEPS:
        window.lesson_move(1)
    assert window.settings.tutorial_complete
    assert window.tabs.currentIndex() == 0
    window.close()
    app.processEvents()
