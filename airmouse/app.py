import sys
import time
from dataclasses import replace
from PySide6.QtCore import Qt, QTimer, Signal, QObject, QPointF
from PySide6.QtGui import QImage, QPixmap, QPainter, QColor
from PySide6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QTabWidget, QFormLayout, QComboBox, QDoubleSpinBox, QSpinBox,
    QCheckBox, QMessageBox, QProgressBar)
from . import APP_NAME, VERSION
from . import config
from .core import Engine
from .tracking import CameraWorker
from . import design


class Signals(QObject):
    start = Signal()
    stop = Signal()


class Practice(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumHeight(210)
        self.position = QPointF(220, 90)
        self.message = "Move your hand to explore this space"
        self.held = set()
        self.last_click = 0.

    def accept(self, events):
        for kind, *args in events:
            if kind == "move":
                self.position = QPointF(max(12,min(self.width()-12,self.position.x()+args[0])),max(12,min(self.height()-12,self.position.y()+args[1])))
            elif kind == "down":
                self.held.add(args[0])
                now = time.monotonic()
                self.message = ("Double-click" if now-self.last_click < .5 else "Click / hold to drag") + " · " + args[0]
                self.last_click = now
            elif kind == "up":
                self.held.discard(args[0])
            else:
                self.message = f"{kind.title()}: {args[0]}"
        self.update()

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        painter.fillRect(self.rect(), QColor("#121a1b"))
        painter.setPen(QColor("#263d33"))
        for x in range(20,self.width(),24):
            for y in range(42,self.height(),24):
                painter.drawPoint(x,y)
        painter.setPen(QColor("#365548"))
        painter.setBrush(Qt.NoBrush)
        painter.drawEllipse(QPointF(self.width()*.75,self.height()*.6),23,23)
        painter.drawEllipse(QPointF(self.width()*.75,self.height()*.6),33,33)
        painter.setPen(QColor("#91aaa0"))
        painter.drawText(20, 28, self.message)
        painter.setBrush(QColor("#ffbf69" if self.held else "#a1edc8"))
        painter.drawEllipse(self.position, 10, 10)


STEPS = [
    ("Welcome to AirMouse", "Control your cursor with one hand. Everything is processed on this PC.\nStart in Practice mode: it never moves your Windows cursor."),
    ("Connect your camera", "Choose a camera number in Settings, then open it on the Control tab.\nKeep your hand fully visible. Disable camera auto-framing if it moves the view."),
    ("Find a comfortable range", "On Control, choose Calibrate and move your palm left, right, up and down\nwithin a comfortable range for five seconds. Repeat after moving the camera."),
    ("Move and clutch", "Extend index and middle fingers; partly curl ring and little fingers.\nMove your hand like a mouse. Open ALL fingers to pause and recenter.\nReturn to the mouse pose to resume without a jump."),
    ("Click and drag", "Tap your index finger down and up to left-click; tap twice to double-click.\nHold it bent to drag. Tap your middle finger for right-click.\nAlternatively choose Pinch mode: pinch thumb and index to click or hold to drag."),
    ("Scroll, zoom and customize", "In Settings, map a finger or pinch to Scroll or Zoom.\nHold that gesture and move your hand up or down. Zoom sends Ctrl + wheel;\nsupport depends on the app. Tune sensitivity and gesture thresholds in Practice."),
    ("Start and stop", "Start: Ctrl + Alt + S. Stop: Ctrl + Alt + X.\nOpen palm, then close a fist within 1.2 seconds to stop.\nOptional experimental start: index raised, others curled, circle parallel to desk.\nLosing the hand stops control and releases held buttons."),
    ("Try it safely", "Practice first. Desktop control requires completed calibration and this tutorial.\nKeep a physical mouse nearby during this prototype's hardware testing.\nYou can replay these steps any time. No administrator access is needed."),
]


class Window(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = config.load()
        self.engine = Engine(self.settings)
        self.worker = None
        self.output = None
        self.hotkeys = None
        self.last_frame = 0.
        self.sample = None
        self.calibration = None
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
        if sys.platform == "win32":
            try:
                from pynput.keyboard import GlobalHotKeys
                self.hotkeys = GlobalHotKeys({"<ctrl>+<alt>+s": self.signals.start.emit, "<ctrl>+<alt>+x": self.signals.stop.emit})
                self.hotkeys.start()
            except Exception as exc:
                self.notice.setText(f"Global shortcuts unavailable: {exc}. Desktop control is disabled.")
        else:
            self.notice.setText("Practice mode available. Windows desktop control requires a Windows PC.")
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.tick)
        self.timer.start(30)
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

    def apply_settings(self):
        self.close_camera()
        old_camera = (self.settings.camera,self.settings.mirror)
        for name,control in self.controls.items():
            value = control.isChecked() if isinstance(control,QCheckBox) else control.currentText() if isinstance(control,QComboBox) else control.value()
            setattr(self.settings,name,value)
        if old_camera != (self.settings.camera,self.settings.mirror):
            self.settings.calibrated = False
        self.persist()
        self.notice.setText("Settings applied. Reopen camera and practice before desktop control.")

    def open_camera(self):
        self.close_camera()
        if self.worker and self.worker.is_alive():
            self.notice.setText("Previous camera is still shutting down. Try again shortly.")
            return
        self.worker = CameraWorker(replace(self.settings))
        self.last_frame = 0.
        self.worker.start()
        self.notice.setText("Opening camera…")

    def close_camera(self):
        self.stop()
        self.calibration = None
        self.progress.hide()
        if self.worker:
            self.worker.quit.set()
            self.worker.join(timeout=.3)
            if not self.worker.is_alive():
                self.worker = None
        self.sample = None
        self.video.setText("Camera is off")

    def start(self):
        if self.calibration is not None:
            return
        if not self.worker or self.worker.quit.is_set() or not self.sample or time.monotonic()-self.sample.t > .25:
            self.notice.setText("Open camera and show one hand before starting.")
            return
        self.dispatch(self.engine.start())

    def stop(self):
        self.dispatch(self.engine.stop())
        if self.output:
            self.output.release()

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
        self.practice.accept(events)
        if self.output:
            try:
                self.output.send(events)
            except Exception as exc:
                message = str(exc)
                self.desktop.setChecked(False)
                self.engine.stop()
                self.notice.setText(message)

    def calibrate(self):
        self.desktop.setChecked(False)
        self.stop()
        if not self.sample or time.monotonic()-self.sample.t > .25:
            self.notice.setText("Open camera and show one hand before calibration.")
            return
        self.settings.calibrated = False
        self.calibration = (time.monotonic(), [])
        self.progress.setValue(0)
        self.progress.show()
        self.notice.setText("For 5 seconds, move your palm left, right, up and down through a comfortable range.")

    def tick(self):
        design.refresh(self)
        if self.output:
            self.dispatch([])
        if not self.worker or self.worker.quit.is_set():
            return
        latest,error = self.worker.read()
        if error:
            self.close_camera()
            self.notice.setText(error)
            return
        now = time.monotonic()
        if latest is None or now-latest[0] > .25:
            if self.engine.enabled:
                self.dispatch(self.engine.lost())
            self.sample = None
            self.status.setText(self.engine.status)
            return
        timestamp,sample,rgb = latest
        if timestamp == self.last_frame:
            return
        self.last_frame,self.sample = timestamp,sample
        height,width,_ = rgb.shape
        image = QImage(rgb.data,width,height,rgb.strides[0],QImage.Format_RGB888).copy()
        self.video.setPixmap(QPixmap.fromImage(image).scaled(self.video.size(),Qt.KeepAspectRatio,Qt.SmoothTransformation))
        if self.calibration is not None:
            began, points = self.calibration
            if sample:
                points.append((sample.x,sample.y))
            self.progress.setValue(min(100,int((now-began)*20)))
            if now-began >= 5:
                self.calibration = None
                self.progress.hide()
                if len(points) >= 30:
                    xs,ys = sorted(p[0] for p in points), sorted(p[1] for p in points)
                    n = len(points)
                    span_x,span_y = xs[int(n*.95)]-xs[int(n*.05)], ys[int(n*.95)]-ys[int(n*.05)]
                    if span_x >= .12 and span_y >= .08:
                        self.settings.sensitivity = float(max(200,min(4000,1000/max(span_x,span_y))))
                        self.settings.calibrated = True
                        self.controls["sensitivity"].setValue(self.settings.sensitivity)
                        self.persist()
                        self.notice.setText("Calibration complete. Practice and adjust sensitivity to taste.")
                    else:
                        self.notice.setText("Range was too small. Repeat with clear left/right AND up/down movement.")
                else:
                    self.notice.setText("Not enough hand samples. Improve lighting and repeat calibration.")
        else:
            self.dispatch(self.engine.update(sample))
        self.status.setText(self.engine.status + (" · DESKTOP" if self.output else " · Practice"))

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
