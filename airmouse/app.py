import sys
import time
from dataclasses import replace
from PySide6.QtCore import Qt, QTimer, Signal, QObject, QPointF, QRectF
from PySide6.QtGui import QImage, QPixmap, QPainter, QColor
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTabWidget, QFormLayout, QComboBox, QDoubleSpinBox, QSpinBox,
    QCheckBox, QMessageBox, QProgressBar)
from . import APP_NAME, VERSION
from . import config
from .core import Engine, TRACKING_TIMEOUT
from .tracking import CameraWorker
from .cameras import CameraDiscovery
from . import design


class Signals(QObject):
    start = Signal()
    stop = Signal()


class Practice(QWidget):
    """Visible action feedback driven by the same events as desktop output."""
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(280)
        self.position = QPointF(160, 165)
        self.message = "Ready to practice — start with your selected hand"
        self.held = set()
        self.presses = {}
        self.clicks = {}
        self.history = []
        self.scroll_offset = 0
        self.zoom = 1.0

    def announce(self, message):
        self.message = message
        if not self.history or self.history[-1] != message:
            self.history.append(message)
            self.history = self.history[-4:]
        self.update()

    def accept(self, events, cancelled=False):
        for kind, *args in events:
            now = time.monotonic()
            if kind == "move":
                dx,dy = args
                self.position = QPointF(max(12,min(self.width()-12,self.position.x()+dx)),max(120,min(self.height()-12,self.position.y()+dy)))
                for button, press in self.presses.items():
                    press[1] += (dx*dx+dy*dy)**.5
                    if press[1] > 8 or now-press[0] > .45:
                        press[2] = True
                        self.message = button.title()+" drag — release your finger to drop"
            elif kind == "down":
                button = args[0]
                self.clicks = {key:value for key,value in self.clicks.items() if key == button}
                self.held.add(button)
                self.presses[button] = [now,0.,False]
                self.announce(button.title()+" button held")
            elif kind == "up":
                button = args[0]
                self.held.discard(button)
                press = self.presses.pop(button,None)
                if not press:
                    continue
                if cancelled:
                    self.clicks.pop(button,None)
                    self.announce("Button released — control paused")
                elif press[2] or now-press[0] > .45:
                    self.clicks.pop(button,None)
                    self.announce(button.title()+" drag released")
                else:
                    previous = self.clicks.get(button)
                    double = previous and now-previous[0] <= .5 and (self.position-previous[1]).manhattanLength() < 20
                    if double:
                        self.clicks.pop(button,None)
                    else:
                        self.clicks[button] = (now,QPointF(self.position))
                    self.announce(button.title()+(" double-click" if double else " single click"))
            elif kind == "scroll":
                self.scroll_offset += args[0]*12
                self.announce("Scroll "+("up" if args[0]>0 else "down")+f" · {abs(args[0])} steps")
            elif kind == "zoom":
                self.zoom = max(.5,min(2.,self.zoom+args[0]*.1))
                self.announce("Zoom "+("in" if args[0]>0 else "out")+f" · {self.zoom:.0%}")
            elif kind == "feedback":
                self.announce(args[0])
        self.update()

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor("#121a1b"))
        painter.setPen(QColor("#a1edc8"))
        painter.drawText(QRectF(14,10,self.width()-28,46),Qt.TextWordWrap,self.message)
        painter.setPen(QColor("#91aaa0"))
        painter.drawText(QRectF(14,58,self.width()-28,48),Qt.TextWordWrap,"Recent: "+" / ".join(self.history[-3:]))
        painter.save()
        painter.setClipRect(0,112,self.width(),max(0,self.height()-112))
        painter.setPen(QColor("#263d33"))
        for y in range(112,self.height()+24,24):
            yy=y+self.scroll_offset%24
            painter.drawLine(14,yy,self.width()-14,yy)
        painter.setPen(QColor("#5c957f"))
        painter.setBrush(Qt.NoBrush)
        center=QPointF(self.width()*.75,112+(self.height()-112)*.5)
        painter.drawEllipse(center,23*self.zoom,23*self.zoom)
        painter.drawEllipse(center,33*self.zoom,33*self.zoom)
        painter.setBrush(QColor("#ffbf69" if self.held else "#a1edc8"))
        painter.drawEllipse(self.position,10,10)
        painter.restore()


STEPS = [
    ("Welcome to AirMouse", "Control your cursor with one hand. Everything is processed on this PC.\nStart in Practice mode: it never moves your Windows cursor."),
    ("Connect your camera", "Choose your camera by name in Preferences, then open it on Overview.\nKeep your hand fully visible. Disable camera auto-framing if it moves the view."),
    ("Find a comfortable range", "On Control, choose Calibrate and move your palm left, right, up and down\nwithin a comfortable range for five seconds. Repeat after moving the camera."),
    ("Move and clutch", "Extend index and middle fingers; partly curl ring and little fingers.\nMove your hand like a mouse. Open ALL fingers to pause and recenter.\nReturn to the mouse pose to resume without a jump."),
    ("Click and drag", "Tap your index finger down and up to left-click; tap twice to double-click.\nHold it bent to drag. Tap your middle finger for right-click.\nAlternatively choose Pinch mode: pinch thumb and index to click or hold to drag."),
    ("Scroll, zoom and customize", "In Settings, map a finger or pinch to Scroll or Zoom.\nHold that gesture and move your hand up or down. Zoom sends Ctrl + wheel;\nsupport depends on the app. Tune sensitivity and gesture thresholds in Practice."),
    ("Start and stop", "Start: Ctrl + Alt + S. Stop: Ctrl + Alt + X.\nOpen palm, then close a fist within 2 seconds to stop.\nGesture start (enabled in Preferences): index raised, others curled, circle parallel to desk.\nLosing the selected hand stops control and releases held buttons."),
    ("Try it safely", "Practice first. Desktop control requires completed calibration and this tutorial.\nKeep a physical mouse nearby during this prototype's hardware testing.\nYou can replay these steps any time. No administrator access is needed."),
]


class Window(QMainWindow):
    def __init__(self, initialize_devices=True):
        super().__init__()
        self.settings = config.load()
        self.engine = Engine(self.settings)
        self.worker = None
        self.output = None
        self.hotkeys = None
        self.last_frame = 0.
        self.sample = None
        self.calibration = None
        self.camera_state = "off"
        self.camera_opened_at = None
        self.missing_since = None
        self.discovery = None
        self.detected_hands = 0
        self.selection_hint = ""
        self.step = 0
        self.setWindowTitle(f"{APP_NAME} · {VERSION} prototype")
        design.shell(self)
        self.make_control()
        self.make_tutorial()
        self.make_settings()
        self.make_roadmap()
        self.signals = Signals()
        self.signals.start.connect(self.start)
        self.signals.stop.connect(self.stop)
        if sys.platform == "win32" and initialize_devices:
            try:
                from pynput.keyboard import GlobalHotKeys
                self.hotkeys = GlobalHotKeys({"<ctrl>+<alt>+s": self.signals.start.emit, "<ctrl>+<alt>+x": self.signals.stop.emit})
                self.hotkeys.start()
            except Exception as exc:
                self.notice.setText(f"Global shortcuts unavailable: {exc}. Desktop control is disabled.")
        elif sys.platform != "win32":
            self.notice.setText("Practice mode available. Windows desktop control requires a Windows PC.")
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(30)
        if initialize_devices:
            QTimer.singleShot(0, self.scan_cameras)
        if not self.settings.tutorial_complete:
            self.tabs.setCurrentIndex(1)

    def button(self, text, callback, layout):
        button = QPushButton(text)
        button.clicked.connect(callback)
        layout.addWidget(button)
        return button

    def make_control(self):
        design.overview(self, Practice)

    def make_tutorial(self):
        design.tutorial(self)

    def show_lesson(self):
        title, body = STEPS[self.step]
        self.lesson_title.setText(f"{self.step+1} / {len(STEPS)}   {title}")
        self.lesson.setText(body)
        self.next_lesson.setText("Finish & practice" if self.step == len(STEPS)-1 else "Next")

    def lesson_move(self, direction):
        if self.step == len(STEPS)-1 and direction == 1:
            self.settings.tutorial_complete = True
            self.persist()
            self.tabs.setCurrentIndex(0)
            self.step = 0
        else:
            self.step = max(0,min(len(STEPS)-1,self.step+direction))
        self.show_lesson()

    def make_settings(self):
        design.preferences(self)

    def make_roadmap(self):
        design.roadmap(self)

    def persist(self):
        try:
            config.save(self.settings)
        except OSError as exc:
            self.notice.setText(f"Could not save settings: {exc}")

    def scan_cameras(self):
        if self.discovery and self.discovery.is_alive():
            return
        self.discovery = CameraDiscovery()
        self.camera_help.setText("Looking for connected cameras…")
        self.rescan_button.setEnabled(False)
        self.discovery.start()

    def update_camera_list(self):
        if not self.discovery or self.discovery.result is None:
            return
        devices, error = self.discovery.result
        self.discovery = None
        self.rescan_button.setEnabled(True)
        combo = self.controls["camera"]
        previous = combo.currentData()
        selected_path = previous.get("path", "") if previous else self.settings.camera_path
        selected_index = previous.get("index") if previous else self.settings.camera
        combo.clear()
        if not devices:
            combo.addItem("No cameras found", None)
            self.camera_help.setText(error or "Connect a webcam, then choose Refresh cameras.")
            return
        # Duplicate friendly names are disambiguated without exposing device indexes.
        counts = {}
        chosen = 0
        for i, device in enumerate(devices):
            counts[device["name"]] = counts.get(device["name"], 0) + 1
            suffix = f" ({counts[device['name']]})" if counts[device["name"]] > 1 else ""
            combo.addItem(device["name"] + suffix, device)
            if (selected_path and device["path"] == selected_path) or (not selected_path and device["index"] == selected_index):
                chosen = i
        combo.setCurrentIndex(chosen)
        self.camera_help.setText("Choose your webcam. Save preferences before switching cameras.")

    def apply_settings(self):
        device = self.controls["camera"].currentData()
        if not device:
            self.camera_help.setText("Choose an available camera first. Use Refresh cameras if needed.")
            return
        self.close_camera()
        old_camera = (self.settings.camera, self.settings.camera_path, self.settings.mirror)
        for name, control in self.controls.items():
            if name == "camera":
                self.settings.camera = device["index"]
                self.settings.camera_name = device["name"]
                self.settings.camera_path = device["path"]
                continue
            value = control.isChecked() if isinstance(control,QCheckBox) else control.currentData() if isinstance(control,QComboBox) else control.value()
            setattr(self.settings,name,value)
        if old_camera != (self.settings.camera,self.settings.camera_path,self.settings.mirror):
            self.settings.calibrated = False
        self.persist()
        self.notice.setText("Preferences saved. Reopen your camera and try Practice.")
        self.camera_help.setText("Preferences saved. Return to Overview and open your camera.")

    def toggle_camera(self):
        if self.camera_state in ("on", "opening"):
            self.close_camera()
        elif self.camera_state != "closing":
            self.open_camera()

    def open_camera(self):
        # Repeated requests must never restart a running camera.
        if self.worker and self.worker.is_alive():
            return
        device = self.controls["camera"].currentData()
        if device:
            if self.settings.camera != device["index"] or (self.settings.camera_path and self.settings.camera_path != device["path"]):
                self.settings.calibrated = False
            self.settings.camera = device["index"]
            self.settings.camera_name = device["name"]
            self.settings.camera_path = device["path"]
        self.stop()
        self.sample = None
        self.detected_hands = 0
        self.last_frame = 0.
        self.missing_since = None
        self.camera_state = "opening"
        self.camera_opened_at = time.monotonic()
        self.worker = CameraWorker(replace(self.settings))
        self.worker.start()
        self.selection_hint = "Show only your " + self.settings.controlling_hand + " hand first to assign it."
        self.notice.setText("Opening camera…")
        design.refresh(self)

    def close_camera(self):
        self.desktop.setChecked(False)
        self.stop()
        self.calibration = None
        self.progress.hide()
        if self.worker:
            self.worker.quit.set()
            self.worker.join(timeout=.3)
            if not self.worker.is_alive():
                self.worker = None
        self.camera_state = "closing" if self.worker else "off"
        self.sample = None
        self.detected_hands = 0
        self.last_frame = 0.
        self.missing_since = None
        self.camera_opened_at = None
        self.video.setText("Your camera is off")
        self.notice.setText("Closing camera…" if self.worker else "Camera closed. Open it when you're ready.")
        design.refresh(self)

    def reassign_hand(self):
        self.desktop.setChecked(False)
        self.stop()
        self.sample = None
        self.selection_hint = "Show only your control hand to assign it."
        if self.worker:
            self.worker.reset_selection.set()
        self.notice.setText("Show only your " + self.settings.controlling_hand + " hand. It will be assigned without using the camera's left/right label.")

    def start_practice(self):
        self.desktop.setChecked(False)
        self.start()

    def start(self):
        if self.calibration is not None:
            self.notice.setText("Finish calibration first, then press Start to move the practice cursor.")
            return
        if not self.worker or self.worker.quit.is_set() or not self.sample or time.monotonic()-self.sample.t > TRACKING_TIMEOUT:
            self.notice.setText("Open camera and show one hand before starting.")
            return
        self.missing_since = None
        self.dispatch(self.engine.start())
        self.practice.announce("Control started")
        # Anchor the neutral pose immediately; never move from an old sample.
        self.dispatch(self.engine.update(self.sample))
        self.notice.setText("Control started. Open your palm to recenter; Ctrl Alt X stops.")
        design.refresh(self)

    def stop(self):
        was_enabled = self.engine.enabled
        self.dispatch(self.engine.stop())
        if was_enabled:
            self.practice.announce("Control stopped")
        self.missing_since = None
        if self.output:
            self.output.release()
        design.refresh(self)

    def toggle_desktop(self, checked):
        self.stop()
        if self.output:
            self.output.close()
            self.output = None
        if checked:
            if not (self.settings.calibrated and self.settings.tutorial_complete and self.hotkeys):
                self.desktop.setChecked(False)
                self.notice.setText("Desktop control requires Windows shortcuts, completed tutorial and calibration.")
                return
            try:
                from .output import DesktopOutput
                self.output = DesktopOutput()
                self.notice.setText("Desktop control ready. Start deliberately; Ctrl Alt X stops.")
            except Exception as exc:
                self.desktop.setChecked(False)
                self.notice.setText(str(exc))

    def dispatch(self, events):
        self.practice.accept(events, cancelled=self.engine.status != "Tracking")
        if self.output:
            try:
                self.output.send(events)
            except Exception as exc:
                message = str(exc)
                failed = self.output
                self.output = None
                self.desktop.blockSignals(True)
                self.desktop.setChecked(False)
                self.desktop.blockSignals(False)
                self.practice.accept(self.engine.stop())
                try:
                    failed.close()
                except Exception:
                    pass
                self.notice.setText(message)

    def calibrate(self):
        self.desktop.setChecked(False)
        self.stop()
        if not self.sample or time.monotonic()-self.sample.t > TRACKING_TIMEOUT:
            self.notice.setText("Open camera and show one hand before calibration.")
            return
        self.settings.calibrated = False
        self.calibration = (time.monotonic(), [])
        self.progress.setValue(0)
        self.progress.show()
        self.notice.setText("Move your palm left, right, up and down for 5 seconds. Cursor control is paused.")
        design.refresh(self)

    def advance_calibration(self, now, sample=None):
        if self.calibration is None:
            return
        began, points = self.calibration
        if sample is not None:
            points.append((sample.x, sample.y))
        elapsed = now-began
        self.progress.setValue(min(100, int(elapsed*20)))
        self.progress.setFormat(f"Calibration: {max(0., 5-elapsed):.1f}s remaining · {len(points)} samples")
        if elapsed < 5:
            return
        self.calibration = None
        self.progress.hide()
        if len(points) < 15:
            self.notice.setText("Calibration could not track enough hand samples. Keep one hand visible and try again.")
            return
        xs, ys = sorted(p[0] for p in points), sorted(p[1] for p in points)
        n = len(points)
        span_x = xs[int(n*.95)]-xs[int(n*.05)]
        span_y = ys[int(n*.95)]-ys[int(n*.05)]
        if span_x < .12 or span_y < .08:
            self.notice.setText("Calibration needs more movement. Try again: move left/right AND up/down.")
            return
        self.settings.sensitivity = float(max(200, min(4000, 1000/max(span_x, span_y))))
        self.settings.calibrated = True
        self.controls["sensitivity"].setValue(self.settings.sensitivity)
        self.persist()
        self.notice.setText("Calibration complete. Press Start, then extend index + middle fingers to move the practice cursor.")

    def missing_tracking(self, now, stale=False):
        self.engine.circle.reset()
        if not self.engine.enabled:
            return
        if self.missing_since is None:
            self.missing_since = now
        if stale or now-self.missing_since >= TRACKING_TIMEOUT:
            self.dispatch(self.engine.lost())
        else:
            # Release immediately, then allow a short dropout to reanchor neutrally.
            self.dispatch(self.engine.pause_tracking())

    def tick(self):
        # One renderer owns all camera/session text, including early-return paths.
        try:
            self.update_camera_list()
            self.poll_camera()
        finally:
            design.refresh(self)

    def poll_camera(self):
        now = time.monotonic()
        if self.output:
            self.dispatch([])
        if not self.worker:
            self.advance_calibration(now)
            return
        if self.worker.quit.is_set():
            if not self.worker.is_alive():
                self.worker = None
                self.camera_state = "off"
                if self.notice.text() == "Closing camera…":
                    self.notice.setText("Camera closed. Open it when you're ready.")
            return
        latest, error = self.worker.read()
        if error:
            self.close_camera()
            self.notice.setText(error)
            return
        if latest is None:
            if self.camera_state == "opening" and now-self.camera_opened_at >= 15:
                self.close_camera()
                self.notice.setText("Camera did not deliver a frame within 15 seconds. Check permissions or choose another camera in Preferences.")
            self.advance_calibration(now)
            return
        timestamp, sample, rgb = latest[:3]
        if now-timestamp > TRACKING_TIMEOUT:
            self.sample = None
            self.missing_tracking(now, stale=True)
            self.advance_calibration(now)
            return
        new_frame = timestamp != self.last_frame
        if new_frame:
            self.last_frame, self.sample = timestamp, sample
            self.detected_hands = latest[3] if len(latest) > 3 else int(sample is not None)
            self.selection_hint = latest[4] if len(latest)>4 else ""
            if self.camera_state == "opening":
                self.camera_state = "on"
                self.notice.setText("Camera ready. Calibrate your range, then press Start to practice.")
            height, width, _ = rgb.shape
            image = QImage(rgb.data, width, height, rgb.strides[0], QImage.Format_RGB888).copy()
            self.video.setPixmap(QPixmap.fromImage(image))
        if self.calibration is not None:
            self.advance_calibration(now, sample if new_frame else None)
            return
        if sample is None:
            self.missing_tracking(now)
            return
        if new_frame:
            # A long gap must not silently resume, even if the next poll finds a hand.
            if self.missing_since is not None and now-self.missing_since >= TRACKING_TIMEOUT:
                if self.engine.enabled:
                    self.dispatch(self.engine.lost())
            self.missing_since = None
            previous_status = self.engine.status
            self.dispatch(self.engine.update(sample))
            if self.engine.status != previous_status and self.engine.status.startswith(("Clutched", "Hand lost")):
                self.practice.announce(self.engine.status)
            if any(word in self.practice.message for word in ("Start gesture detected", "Stop gesture detected")):
                self.notice.setText(self.practice.message)

    def closeEvent(self,event):
        self.timer.stop()
        self.close_camera()
        if self.output:
            self.output.close()
        if self.hotkeys:
            self.hotkeys.stop()
        self.persist()
        event.accept()


def apply_theme(app):
    app.setStyle("Fusion")
    app.setStyleSheet(design.STYLE)

def main():
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)
    apply_theme(app)
    window = Window()
    window.show()
    sys.exit(app.exec())
