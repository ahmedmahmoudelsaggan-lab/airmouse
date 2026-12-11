import os
os.environ.setdefault('QT_QPA_PLATFORM','offscreen')
from types import SimpleNamespace
import pytest
from PySide6.QtWidgets import QApplication
from airmouse import app as ui

@pytest.fixture
def practice(monkeypatch):
    app=QApplication.instance() or QApplication([])
    now=[10.]
    monkeypatch.setattr(ui,'time',SimpleNamespace(monotonic=lambda:now[0]))
    widget=ui.Practice()
    widget.resize(500,280)
    yield widget,now
    widget.close()

def tap(w,now,button):
    w.accept([('down',button)])
    now[0]+=.1
    w.accept([('up',button)])

def test_completed_clicks_and_same_button_double_click(practice):
    w,now=practice
    tap(w,now,'left')
    assert w.message=='Left single click'
    now[0]+=.1
    tap(w,now,'right')
    assert w.message=='Right single click'
    now[0]+=.1
    tap(w,now,'right')
    assert w.message=='Right double-click'
    assert len(w.history)<=4

def test_drag_and_cancel_are_not_clicks(practice):
    w,now=practice
    w.accept([('down','left'),('move',20,0)])
    assert 'drag' in w.message
    w.accept([('up','left')])
    assert w.message=='Left drag released'
    w.accept([('down','right')])
    w.accept([('up','right')],cancelled=True)
    assert 'paused' in w.message and not w.clicks

def test_scroll_zoom_and_gesture_feedback(practice):
    w,_=practice
    w.accept([('scroll',-3)])
    assert w.scroll_offset==-36 and w.message=='Scroll down · 3 steps'
    w.accept([('zoom',2)])
    assert w.zoom==1.2 and 'Zoom in' in w.message
    w.accept([('feedback','Start gesture detected')])
    assert w.message=='Start gesture detected'
    w.accept([('feedback','Stop gesture detected')])
    assert w.message=='Stop gesture detected'
