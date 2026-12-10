"""Packaged-app smoke test. No camera opened, no mouse/keyboard events sent."""
import json
import os
import traceback
from pathlib import Path


def run(report_path):
    report = {"ok": False}
    try:
        os.environ["QT_QPA_PLATFORM"] = "offscreen"
        import numpy as np
        import mediapipe as mp
        from PySide6.QtWidgets import QApplication
        from .app import Window, apply_theme
        from .cameras import enumerate_devices
        report["enumerated_cameras"] = len(enumerate_devices())
        with mp.solutions.hands.Hands(model_complexity=1, max_num_hands=2) as hands:
            result = hands.process(np.zeros((480,640,3),dtype=np.uint8))
            assert not result.multi_hand_landmarks
        app = QApplication.instance() or QApplication([])
        apply_theme(app)
        window = Window(initialize_devices=False)
        window.timer.stop()
        assert not window.desktop.isChecked()
        assert window.open_button.text() == "Open camera"
        assert window.controls["camera"].count() >= 1
        window.close()
        app.processEvents()
        report["ok"] = True
    except Exception:
        report["error"] = traceback.format_exc()
    path = Path(report_path)
    path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(report,indent=2),encoding="utf-8")
    return 0 if report["ok"] else 1
