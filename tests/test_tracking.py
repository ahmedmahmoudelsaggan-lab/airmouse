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



def detection(*items):
    # x, raw model label, label confidence; anatomical assumptions are deliberately absent.
    return SimpleNamespace(
        multi_hand_landmarks=[SimpleNamespace(landmark=[SimpleNamespace(x=x,y=.5)]) for x,_,_ in items],
        multi_handedness=[SimpleNamespace(classification=[SimpleNamespace(label=label,score=score)]) for _,label,score in items])


def test_one_hand_is_accepted_even_with_reversed_or_uncertain_label():
    from airmouse.tracking import HandSelector
    for label,score in [('Right',.99),('Left',.51)]:
        selector=HandSelector()
        assert selector.update(detection((.3,label,score)),0)==0
        assert selector.update(detection((.31,label,score)),.03)==0


def test_assignment_survives_second_hand_and_reordered_detections():
    from airmouse.tracking import HandSelector
    selector=HandSelector()
    assert selector.update(detection((.3,'Right',.99)),0)==0
    assert selector.update(detection((.8,'Left',.99),(.31,'Right',.99)),.03)==1
    assert selector.update(detection((.32,'Right',.99),(.8,'Left',.99)),.06)==0
    assert selector.update(detection((.8,'Left',.99)),.09) is None
    assert selector.update(detection((.8,'Left',.99)),.8) is None
    assert selector.update(detection((.4,'Right',.99)),.9)==0


def test_two_hands_first_request_assignment_and_crossing_pauses():
    from airmouse.tracking import HandSelector
    selector=HandSelector()
    assert selector.update(detection((.3,'Left',.99),(.8,'Right',.99)),0) is None
    assert selector.update(detection((.3,'Left',.99)),.03)==0
    assert selector.update(detection((.31,'Left',.99),(.32,'Right',.99)),.06) is None


def test_brief_label_noise_does_not_reject_stationary_control_hand():
    from airmouse.tracking import HandSelector
    selector=HandSelector()
    assert selector.update(detection((.3,'Left',.99)),0)==0
    assert selector.update(detection((.31,'Right',.99)),.03)==0
    assert selector.label=='Left'
