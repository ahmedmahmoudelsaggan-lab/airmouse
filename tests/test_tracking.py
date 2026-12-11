from types import SimpleNamespace
import sys
from airmouse.tracking import extract, CameraWorker
from airmouse.core import Settings


def test_mirrored_left_and_right_mouse_poses_have_equal_recognition():
    points=[(.5,.8,0.) for _ in range(21)]
    for i,p in {0:(.5,.9,0),1:(.35,.8,0),2:(.25,.75,0),4:(.25,.85,0),5:(.4,.7,0),6:(.4,.5,0),8:(.4,.3,0),9:(.5,.7,0),10:(.5,.45,0),12:(.5,.2,0),13:(.6,.7,0),14:(.6,.55,0),16:(.55,.7,0),17:(.7,.7,0),18:(.7,.6,0),20:(.65,.72,0)}.items():
        points[i]=p
    def sample(mirror):
        return extract([SimpleNamespace(x=1-x if mirror else x,y=y,z=z) for x,y,z in points],1.,Settings())
    left,right=sample(False),sample(True)
    assert left.index and left.middle and left.mouse
    assert right.index and right.middle and right.mouse
    assert left.pinch==right.pinch and left.palm==right.palm


def test_camera_import_failure_is_reported(monkeypatch):
    monkeypatch.setitem(sys.modules,"cv2",None)
    worker=CameraWorker(Settings())
    worker.run()
    assert worker.error


def test_selected_left_hand_ignores_order_and_mirror_setting():
    from airmouse.tracking import select_hand
    def result(labels):
        return SimpleNamespace(multi_handedness=[SimpleNamespace(classification=[SimpleNamespace(label=label,score=.98)]) for label in labels])
    assert select_hand(result(['Right','Left']),Settings())==1
    assert select_hand(result(['Left','Right']),Settings())==0
    assert select_hand(result(['Right']),Settings()) is None
    assert select_hand(result(['Left']),Settings())==0
    assert select_hand(result(['Left','Right']),Settings(mirror=False))==1
    assert select_hand(result(['Right','Left']),Settings(controlling_hand='right'))==0
    assert select_hand(result(['Left','Left']),Settings()) is None


def test_low_confidence_selected_hand_does_not_control():
    from airmouse.tracking import select_hand
    result=SimpleNamespace(multi_handedness=[SimpleNamespace(classification=[SimpleNamespace(label='Left',score=.55)])])
    assert select_hand(result,Settings()) is None
