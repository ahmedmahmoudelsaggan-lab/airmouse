import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from types import SimpleNamespace
import threading
import numpy as np
import pytest
from PySide6.QtWidgets import QApplication
from airmouse import app as ui
from airmouse.core import Sample


class FakeCamera:
    instances = []
    def __init__(self, settings):
        self.settings = settings
        self.quit = threading.Event()
        self.reset_selection = threading.Event()
        self.alive = False
        self.latest = None
        self.error = ""
        self.slow_close = False
        self.instances.append(self)
    def start(self): self.alive = True
    def is_alive(self): return self.alive
    def join(self, timeout=None):
        if not self.slow_close: self.alive = False
    def read(self): return self.latest, self.error


class FakeDiscovery:
    def __init__(self): self.result = None
    def is_alive(self): return False
    def start(self): self.result = ([], "")


@pytest.fixture
def session(tmp_path, monkeypatch):
    monkeypatch.setenv("LOCALAPPDATA",str(tmp_path))
    monkeypatch.setattr(ui,"CameraWorker",FakeCamera)
    monkeypatch.setattr(ui,"CameraDiscovery",FakeDiscovery)
    now = [10.]
    monkeypatch.setattr(ui,"time",SimpleNamespace(monotonic=lambda:now[0]))
    app = QApplication.instance() or QApplication([])
    window = ui.Window()
    window.timer.stop()
    window.open_camera()
    worker = window.worker
    def feed(t, sample="neutral", **pose):
        now[0] = t
        value = Sample(t,pose.pop("x",.5),pose.pop("y",.5),**pose) if sample == "neutral" else sample
        worker.latest = (t,value,np.zeros((120,160,3),dtype=np.uint8),int(value is not None))
        window.tick()
    yield window,worker,now,feed
    window.close()
    app.processEvents()


def test_toggle_and_first_frame_clear_opening_message(session):
    w,worker,now,feed=session
    assert w.open_button.text()=="Cancel opening"
    w.open_camera()
    assert w.worker is worker
    feed(10.)
    assert w.open_button.text()=="Close camera"
    assert w.camera_badge.text()=="CAMERA ON"
    assert "Opening" not in w.notice.text()
    w.open_button.click()
    assert w.worker is None
    assert w.open_button.text()=="Open camera"
    assert not w.engine.enabled


def test_status_is_identical_between_frame_ticks(session):
    w,_,now,feed=session
    feed(10.)
    w.start()
    text=w.status.text()
    assert text.endswith(" · Practice mode")
    for t in [10.01,10.02,10.03]:
        now[0]=t
        w.tick()
        assert w.status.text()==text
    feed(10.04)
    assert w.status.text()==text


def test_initial_missing_hand_is_not_a_lost_session(session):
    w,_,_,feed=session
    feed(10.,sample=None)
    assert "lost" not in w.status.text().lower()
    feed(10.04)
    assert w.status.text()=="Hand detected — press Start · Practice mode"
    assert not w.engine.enabled


def test_practice_moves_only_after_start_and_neutral_pose(session):
    w,_,_,feed=session
    feed(10.)
    before=w.practice.position.x()
    feed(10.04,x=.51)
    assert w.practice.position.x()==before
    w.start()
    feed(10.08,x=.52)
    assert w.practice.position.x()>before
    assert w.output is None
    feed(10.12,ring=True,little=True,thumb=True)
    paused=w.practice.position.x()
    feed(10.16,x=.8,y=.8)
    assert w.practice.position.x()==paused
    feed(10.20,x=.81,y=.8)
    assert w.practice.position.x()>paused


def test_brief_dropout_releases_drag_then_reanchors(session):
    w,_,_,feed=session
    feed(10.)
    w.start()
    feed(10.04,index=False)
    feed(10.12,index=False)
    assert w.engine.held=={"left"}
    feed(10.16,sample=None)
    assert w.engine.enabled and not w.engine.held and not w.practice.held
    position=w.practice.position.x()
    feed(10.24,x=.8,index=False)
    assert not w.engine.held
    feed(10.28,x=.8)
    assert w.practice.position.x()==position
    feed(10.32,x=.81)
    assert w.practice.position.x()>position


def test_sustained_loss_requires_explicit_restart(session):
    w,_,_,feed=session
    feed(10.)
    w.start()
    feed(10.1,sample=None)
    feed(10.7,sample=None)
    assert not w.engine.enabled
    feed(10.75)
    assert "press Start" in w.status.text()
    assert not w.engine.enabled


def test_late_reacquisition_does_not_resume(session):
    w,_,_,feed=session
    feed(10.)
    w.start()
    feed(10.1,sample=None)
    feed(10.7)
    assert not w.engine.enabled


def test_stale_video_releases_and_stops(session):
    w,_,now,feed=session
    feed(10.)
    w.start()
    feed(10.04,index=False)
    feed(10.12,index=False)
    now[0]=10.7
    w.tick()
    assert not w.engine.enabled and not w.engine.held
    assert w.sample is None


def test_calibration_finishes_without_new_frames(session):
    w,_,now,feed=session
    feed(10.)
    w.calibrate()
    now[0]=15.1
    w.tick()
    assert w.calibration is None
    assert not w.settings.calibrated
    assert "not track enough" in w.notice.text()


def test_calibration_success_then_practice_moves(session):
    w,_,_,feed=session
    feed(10.)
    w.calibrate()
    for i in range(1,51):
        feed(10+i*.1,x=.3+.3*(i%10)/9,y=.3+.3*(i%8)/7)
    assert w.calibration is None and w.settings.calibrated
    assert "Press Start" in w.notice.text()
    assert not w.engine.enabled
    w.start()
    position=w.practice.position.x()
    feed(15.04,x=w.sample.x+.01,y=w.sample.y)
    assert w.practice.position.x()>position


def test_calibration_counts_unique_frames(session):
    w,_,now,feed=session
    feed(10.)
    w.calibrate()
    feed(10.04)
    for t in [10.05,10.06,10.07]:
        now[0]=t
        w.tick()
    assert len(w.calibration[1])==1


def test_camera_names_select_device_and_invalidate_range(session):
    w,_,_,_=session
    w.settings.calibrated=True
    w.discovery=SimpleNamespace(result=([
        {"index":0,"name":"Integrated Webcam","path":"builtin"},
        {"index":2,"name":"Insta360 Link","path":"usb"}],""))
    w.update_camera_list()
    camera=w.controls["camera"]
    assert [camera.itemText(i) for i in range(camera.count())]==["Integrated Webcam","Insta360 Link"]
    camera.setCurrentIndex(1)
    w.apply_settings()
    assert w.settings.camera==2 and w.settings.camera_name=="Insta360 Link"
    assert not w.settings.calibrated
    w.open_camera()
    assert w.worker.settings.camera==2


def test_import_or_camera_error_clears_opening_state(session):
    w,worker,_,_=session
    worker.error="Missing tracking library"
    w.tick()
    assert w.camera_state=="off"
    assert w.open_button.text()=="Open camera"
    assert w.notice.text()=="Missing tracking library"


def test_slow_camera_shutdown_disables_reopen(session):
    w,worker,_,feed=session
    feed(10.)
    worker.slow_close=True
    w.toggle_camera()
    assert w.camera_state=="closing" and not w.open_button.isEnabled()
    worker.alive=False
    w.tick()
    assert w.camera_state=="off" and w.open_button.isEnabled()


def test_start_practice_disconnects_desktop_output(session):
    w,_,_,feed=session
    feed(10.)
    closed=[]
    w.desktop.blockSignals(True)
    w.desktop.setChecked(True)
    w.desktop.blockSignals(False)
    w.output=SimpleNamespace(send=lambda events:None,release=lambda:None,close=lambda:closed.append(True))
    w.start_practice()
    assert closed and w.output is None and not w.desktop.isChecked()
    assert w.engine.enabled


def test_failed_output_detaches_without_recursive_dispatch(session):
    w,_,_,feed=session
    feed(10.)
    w.start()
    closed=[]
    def fail(events): raise RuntimeError("Input unavailable")
    w.output=SimpleNamespace(send=fail,close=lambda:closed.append(True))
    w.dispatch([])
    assert closed and w.output is None and not w.engine.enabled
    assert w.notice.text()=="Input unavailable"


def test_gestures_start_and_stop_practice_without_buttons(session):
    import math
    w,_,_,feed=session
    for i in range(41):
        angle=2*math.pi*i/40
        feed(10+i*.03,middle=False,tip_x=.5+.04*math.cos(angle),tip_z=.04*math.sin(angle))
    assert w.engine.enabled
    assert 'Start gesture detected' in w.practice.history
    feed(11.3)
    feed(11.4,x=.52)
    feed(11.5,ring=True,little=True,thumb=False)
    feed(11.6)
    feed(11.7,index=False,middle=False)
    assert not w.engine.enabled
    assert w.practice.message=='Stop gesture detected'
    assert w.output is None


def test_reassign_hand_stops_and_clears_sample(session):
    w,worker,_,feed=session
    feed(10.)
    w.start()
    w.reassign_hand()
    assert not w.engine.enabled and w.sample is None
    assert worker.reset_selection.is_set()
