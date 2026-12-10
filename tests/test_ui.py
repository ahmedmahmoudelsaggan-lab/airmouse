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


def test_sidebar_navigation_and_stop_remain_available(tmp_path, monkeypatch):
    from PySide6.QtWidgets import QPushButton
    from airmouse.app import apply_theme
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    app = QApplication.instance() or QApplication([])
    apply_theme(app)
    window = Window()
    window.show()
    window.navigation.button(2).click()
    assert window.tabs.currentIndex() == 2
    window.engine.start()
    stop = next(b for b in window.findChildren(QPushButton) if b.text() == "Stop control")
    assert stop.isVisible()
    stop.click()
    assert not window.engine.enabled
    window.close()
    app.processEvents()


def test_small_window_scrolls_without_overlapping_camera_actions(tmp_path, monkeypatch):
    from PySide6.QtWidgets import QScrollArea
    from airmouse.app import apply_theme
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path))
    app = QApplication.instance() or QApplication([])
    apply_theme(app)
    window = Window()
    window.resize(1040, 760)
    window.tabs.setCurrentIndex(0)
    window.show()
    app.processEvents()
    assert window.video.geometry().bottom() < window.open_button.geometry().top()
    assert any(s.verticalScrollBar().maximum() > 0 for s in window.tabs.widget(0).findChildren(QScrollArea))
    assert window.start_button.isVisible()
    window.close()
    app.processEvents()
