from dataclasses import replace
import math
from airmouse.core import Engine, Sample, Settings, CircleDetector


def frame(t, **kwargs):
    return Sample(t,.5,.5,**kwargs)


def ready(settings=None):
    engine = Engine(settings)
    engine.start()
    engine.update(frame(0))
    return engine


def press(engine, start=.1, **kwargs):
    engine.update(frame(start, **kwargs))
    return engine.update(frame(start+.07, **kwargs))


def test_tap_drag_release_and_double_click():
    e = ready()
    assert ("down","left") in press(e,index=False)
    assert ("down","left") not in e.update(frame(.2,index=False))
    assert ("up","left") in press(e,.23)
    assert ("down","left") in press(e,.33,index=False)
    assert ("up","left") in press(e,.43)


def test_middle_right_and_remapped_zoom():
    e = ready()
    assert ("down","right") in press(e,middle=False)
    e = ready(Settings(middle_action="zoom"))
    press(e,middle=False)
    result = e.update(Sample(.2,.5,.4,middle=False))
    assert ("zoom",3) in result
    assert not any(item[0]=="move" for item in result)


def test_clutch_releases_and_reanchors_without_jump():
    e = ready()
    press(e,index=False)
    events = e.update(frame(.2,ring=True,little=True,thumb=True))
    assert ("up","left") in events
    assert e.update(Sample(.25,.9,.8)) == []
    assert e.enabled
    assert not e.held


def test_palm_then_fist_stops():
    e = ready()
    e.update(frame(.1,ring=True,little=True,thumb=True))
    e.update(frame(.2,index=False,middle=False))
    assert not e.enabled


def test_fist_without_palm_is_not_stop_and_cannot_click_before_neutral():
    e = Engine()
    e.start()
    assert e.update(frame(0,index=False,middle=False)) == []
    assert e.enabled and not e.held


def test_loss_releases_and_requires_restart():
    e = ready()
    press(e,index=False)
    assert ("up","left") in e.update(None)
    assert not e.enabled
    assert e.update(frame(.2)) == []


def test_stale_frames_stop_and_release():
    e = ready()
    press(e,index=False)
    assert ("up","left") in e.update(frame(1,index=False))
    assert not e.enabled


def test_noise_does_not_click():
    e = ready()
    e.update(frame(.1,index=False))
    result = e.update(frame(.12))
    assert not e.held
    assert not any(x[0]=="down" for x in result)


def test_pinch_mode_and_release():
    e = ready(Settings(click_mode="pinch"))
    assert ("down","left") in press(e,pinch=True,index=False)
    assert ("up","left") in press(e,.2)


def test_fast_movement_has_higher_gain():
    def movement(dt,dx):
        e = ready(Settings(smoothing=.001))
        result = e.update(Sample(dt,.5+dx,.5))
        return next(x[1] for x in result if x[0]=="move")/dx
    assert movement(.02,.02) > movement(.1,.02)


def test_discontinuity_stops():
    e = ready()
    e.update(Sample(.1,.9,.5))
    assert not e.enabled


def test_horizontal_circle_and_line_rejection():
    detector = CircleDetector()
    found = False
    for i in range(41):
        angle = 2*math.pi*i/40
        found |= detector.update(frame(i*.03,middle=False,tip_x=.5+.04*math.cos(angle),tip_z=.04*math.sin(angle)))
    assert found
    detector.reset()
    assert not any(detector.update(frame(i*.03,middle=False,tip_x=i*.005,tip_z=0)) for i in range(70))


def test_duplicate_actions_do_not_duplicate_button_down():
    e = ready(Settings(index_action="left",middle_action="left"))
    result = press(e,index=False,middle=False)
    assert result.count(("down","left")) == 1


def test_long_palm_then_mouse_resumes():
    e = ready()
    e.update(frame(.1,ring=True,little=True,thumb=True))
    e.update(frame(2,ring=True,little=True,thumb=True))
    assert e.update(frame(2.1)) == []
    assert e.enabled and e.armed


def test_idle_missing_frames_do_not_report_hand_lost():
    e = Engine()
    assert e.update(None) == []
    assert e.status == "Stopped"


def test_slow_but_fresh_frames_do_not_stop_control():
    e = ready()
    e.update(Sample(.3,.51,.5))
    assert e.enabled
    assert e.status == "Tracking"


def test_stop_sequence_survives_intermediate_mouse_pose_and_thumb_noise():
    e=ready()
    e.update(frame(.1,ring=True,little=True,thumb=False))
    e.update(frame(.2))  # ring and little often close before index and middle
    e.update(frame(.3,index=False))
    events=e.update(frame(.4,index=False,middle=False))
    assert not e.enabled
    assert ('feedback','Stop gesture detected') in events
    assert not e.held


def test_start_circle_after_pointing_idle_without_manual_start():
    e=Engine()
    for i in range(30):
        e.update(frame(i*.03,middle=False,tip_x=.5,tip_z=0))
    events=[]
    for i in range(41):
        angle=2*math.pi*i/40
        events+=e.update(frame(.9+i*.03,middle=False,tip_x=.5+.04*math.cos(angle),tip_z=.04*math.sin(angle)))
    assert e.enabled and not e.held
    assert ('feedback','Start gesture detected') in events


def test_disabled_start_and_incomplete_circle_do_not_activate():
    for setting in [Settings(gesture_start=False),Settings()]:
        e=Engine(setting)
        for i in range(41):
            angle=(2*math.pi if not setting.gesture_start else math.pi)*i/40
            e.update(frame(i*.03,middle=False,tip_x=.5+.04*math.cos(angle),tip_z=.04*math.sin(angle)))
        assert not e.enabled


def test_visible_projected_circle_starts_with_constant_wrist_relative_depth():
    e=Engine()
    for i in range(41):
        angle=2*math.pi*i/40
        e.update(frame(i*.03,middle=False,tip_x=.5+.06*math.cos(angle),tip_y=.4+.025*math.sin(angle),tip_z=-.1))
    assert e.enabled and not e.held


def test_short_pointing_dropout_preserves_circle_but_long_dropout_resets():
    d=CircleDetector()
    found=False
    for i in range(41):
        angle=2*math.pi*i/40
        found |= d.update(frame(i*.03,middle=(i==18),tip_x=.5+.06*math.cos(angle),tip_y=.4+.025*math.sin(angle)))
    assert found
    d.update(frame(2,middle=False,tip_x=.5,tip_y=.4))
    d.update(frame(2.3))
    assert not d.points


def test_projected_line_and_small_jitter_do_not_start():
    for circular in [False,True]:
        e=Engine()
        for i in range(90):
            angle=i*.2
            e.update(frame(i*.03,middle=False,tip_x=.5+(.003*math.cos(angle) if circular else i*.002),tip_y=.4+(.003*math.sin(angle) if circular else i*.001)))
        assert not e.enabled
