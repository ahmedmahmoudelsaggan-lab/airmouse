"""Exercise adapter ordering and timeout without moving any real pointer."""
import sys
import time
from types import SimpleNamespace
import pytest
from airmouse.output import DesktopOutput


class Mouse:
    def __init__(self):
        self.events=[]
    def press(self,b): self.events.append(("down",b))
    def release(self,b): self.events.append(("up",b))
    def move(self,x,y): self.events.append(("move",x,y))
    def scroll(self,x,y): self.events.append(("scroll",x,y))


@pytest.fixture
def output(monkeypatch):
    monkeypatch.setattr(sys,"platform","win32")
    monkeypatch.setitem(sys.modules,"pynput.mouse",SimpleNamespace(Controller=Mouse,Button=SimpleNamespace(left="left",right="right")))
    monkeypatch.setitem(sys.modules,"pynput.keyboard",SimpleNamespace(Controller=Mouse,Key=SimpleNamespace(ctrl="ctrl")))
    driver=DesktopOutput()
    yield driver
    driver.close()


def test_shutdown_releases_buttons(output):
    output.send([("down","left"),("down","right")])
    output.close()
    assert not output.held
    assert ("up","left") in output.mouse.events
    assert ("up","right") in output.mouse.events


def test_watchdog_releases_and_blocks_until_recreated(output):
    output.send([("down","left")])
    with output.lock:
        output.last_beat=time.monotonic()-1
    deadline=time.monotonic()+1
    while not output.timed_out and time.monotonic()<deadline:
        time.sleep(.01)
    assert output.timed_out and not output.held
    with pytest.raises(RuntimeError,match="timeout"):
        output.send([("move",1,1)])


def test_zoom_releases_ctrl_even_on_failure(output):
    def broken(*args): raise RuntimeError("input rejected")
    output.mouse.scroll=broken
    with pytest.raises(RuntimeError):
        output.send([("zoom",1)])
    assert output.keyboard.events == [("down","ctrl"),("up","ctrl")]


def test_subpixel_movement_accumulates(output):
    for _ in range(4): output.send([("move",.25,0)])
    assert sum(e[1] for e in output.mouse.events)==1
