"""Deterministic gesture state machine. No camera, UI, network or OS dependencies."""
from dataclasses import dataclass
from collections import deque
import math

TRACKING_TIMEOUT = 0.5


@dataclass
class Settings:
    sensitivity: float = 1600.0
    acceleration: float = 1.2
    smoothing: float = 0.045  # seconds, frame-rate independent
    click_mode: str = "tap"
    index_action: str = "left"
    middle_action: str = "right"
    pinch_action: str = "left"
    debounce: float = 0.06
    pinch_threshold: float = 0.28
    finger_angle: float = 150.0
    mirror: bool = True
    camera: int = 0
    camera_name: str = ""
    camera_path: str = ""
    gesture_start: bool = True
    controlling_hand: str = "left"
    calibrated: bool = False
    tutorial_complete: bool = False
    scroll_speed: float = 35.0


@dataclass(frozen=True)
class Sample:
    t: float
    x: float
    y: float
    index: bool = True
    middle: bool = True
    ring: bool = False
    little: bool = False
    thumb: bool = False
    pinch: bool = False
    tip_x: float = 0.0
    tip_z: float = 0.0
    tip_y: float | None = None

    @property
    def palm(self):
        return self.index and self.middle and self.ring and self.little

    @property
    def fist(self):
        return not any((self.index, self.middle, self.ring, self.little))

    @property
    def mouse(self):
        return not self.ring and not self.little

    @property
    def pointing(self):
        return self.index and not any((self.middle, self.ring, self.little))


class CircleDetector:
    """Recognize a projected fingertip loop; wrist-relative depth is only a fallback."""
    def __init__(self):
        self.points = deque()
        self.hint = "Raise only your index finger to start."

    def reset(self):
        self.points.clear()
        self.hint = "Raise only your index finger to start."

    def update(self, s):
        if self.points and s.t-self.points[-1][0] > .18 and not s.pointing:
            self.reset()
        if not s.pointing:
            return False
        if self.points and s.t-self.points[-1][0] > TRACKING_TIMEOUT:
            self.reset()
        self.points.append((s.t,s.tip_x,s.tip_y,s.tip_z))
        while self.points and s.t-self.points[0][0] > 3.5:
            self.points.popleft()
        self.hint = "Index recognized — trace a circle with your fingertip."
        pts = list(self.points)
        has_motion = False
        for start in range(0,max(0,len(pts)-11),2):
            loop = pts[start:]
            if not .6 <= loop[-1][0]-loop[0][0] <= 3.0:
                continue
            for axis, minimum in [(2,.018),(3,.025)]:
                if any(p[axis] is None for p in loop):
                    continue
                xs, ys = [p[1] for p in loop],[p[axis] for p in loop]
                width, height = max(xs)-min(xs), max(ys)-min(ys)
                if width < .035 or height < minimum:
                    if not has_motion:
                        self.hint = "Make the circle wider — the camera needs to see a loop."
                    continue
                has_motion = True
                self.hint = "Circle motion detected — finish the loop."
                normalized=[((x-min(xs))/width-.5,(y-min(ys))/height-.5) for x,y in zip(xs,ys)]
                if math.dist(normalized[0],normalized[-1]) > .38:
                    continue
                angles=[math.atan2(y,x) for x,y in normalized]
                turns=[math.atan2(math.sin(b-a),math.cos(b-a)) for a,b in zip(angles,angles[1:])]
                if abs(sum(turns)) > 5.4 and sum(abs(v) for v in turns) < 9.5:
                    self.reset()
                    return True
        return False



class Engine:
    """Emits tuples: move, down, up, scroll or zoom. Palm always releases."""
    def __init__(self, settings=None):
        self.settings = settings or Settings()
        self.enabled = False
        self.status = "Stopped"
        self.previous = None
        self.held = set()
        self.candidate = None
        self.candidate_at = 0.0
        self.stable = frozenset()
        self.armed = False
        self.palm_at = None
        self.velocity = (0., 0.)
        self.circle = CircleDetector()
        self.action_remainder = {}

    def _release(self):
        result = [("up", b) for b in sorted(self.held)]
        self.held.clear()
        self.stable = frozenset()
        self.candidate = None
        self.action_remainder.clear()
        return result

    def start(self):
        events = self.stop()
        self.enabled = True
        self.status = "Ready — show mouse pose"
        return events

    def stop(self):
        events = self._release()
        self.enabled = False
        self.previous = None
        self.velocity = (0., 0.)
        self.armed = False
        self.palm_at = None
        self.circle.reset()
        self.status = "Stopped"
        return events

    def lost(self):
        # Require deliberate reactivation after loss; prevents another hand taking over.
        events = self.stop()
        self.status = "Hand lost — start again"
        return events

    def pause_tracking(self):
        events = self._release()
        self.previous = None
        self.velocity = (0., 0.)
        self.armed = False
        self.palm_at = None
        self.circle.reset()
        if self.enabled:
            self.status = "Tracking paused — show one hand"
        return events

    def update(self, s):
        if s is None:
            self.circle.reset()
            return self.lost() if self.enabled else []
        if not self.enabled:
            if self.settings.gesture_start and self.circle.update(s):
                return self.start() + [("feedback", "Start gesture detected")]
            return []
        if self.previous and (s.t <= self.previous.t or s.t-self.previous.t > TRACKING_TIMEOUT):
            return self.lost()
        if s.palm:
            events = self._release()
            self.palm_at = s.t
            self.previous = None
            self.velocity = (0., 0.)
            self.armed = False
            self.status = "Clutched — reposition your hand"
            return events
        if self.palm_at is not None:
            if s.fist and s.t-self.palm_at < 2.0:
                return self.stop() + [("feedback", "Stop gesture detected")]
            if s.t-self.palm_at >= 2.0:
                self.palm_at = None
            elif not (s.index and s.middle and s.mouse):
                return []
        if not s.mouse:
            events = self._release()
            self.previous = None
            self.armed = False
            self.status = "Show mouse pose or open palm"
            return events
        # A neutral pose must precede every interaction after clutch/start.
        if not self.armed:
            neutral = s.index and s.middle if self.settings.click_mode == "tap" else not s.pinch
            if not neutral:
                self.status = "Ready — extend index and middle fingers" if self.settings.click_mode == "tap" else "Ready — release the pinch"
                return []
            self.armed = True
            self.previous = s
            self.status = "Tracking"
            return []
        actions = set()
        if self.settings.click_mode == "pinch":
            if s.pinch:
                actions.add(self.settings.pinch_action)
        else:
            if not s.index:
                actions.add(self.settings.index_action)
            if not s.middle:
                actions.add(self.settings.middle_action)
        actions.discard("none")
        actions = frozenset(actions)
        if actions != self.candidate:
            self.candidate, self.candidate_at = actions, s.t
        events = []
        if s.t-self.candidate_at >= self.settings.debounce:
            self.stable = actions
        buttons = self.stable & {"left", "right"}
        events += [("up", b) for b in sorted(self.held-buttons)]
        events += [("down", b) for b in sorted(buttons-self.held)]
        self.held = set(buttons)
        old, self.previous = self.previous, s
        self.status = "Tracking"
        if old:
            dt = max(.001, s.t-old.t)
            dx, dy = s.x-old.x, s.y-old.y
            speed = math.hypot(dx, dy)/dt
            if math.hypot(dx, dy) > .15:
                return events + self.lost()
            gain = self.settings.sensitivity * (1 + self.settings.acceleration * min(speed, 2))
            alpha = 1-math.exp(-dt/max(.001, self.settings.smoothing))
            vx = self.velocity[0] + alpha * (dx/dt*gain-self.velocity[0])
            vy = self.velocity[1] + alpha * (dy/dt*gain-self.velocity[1])
            self.velocity = vx, vy
            modes = self.stable & {"scroll", "zoom"}
            if modes:
                for mode in sorted(modes):
                    total = self.action_remainder.get(mode, 0.) - dy*self.settings.scroll_speed
                    steps = math.trunc(total)
                    self.action_remainder[mode] = total-steps
                    if steps:
                        events.append((mode, steps))
            else:
                events.append(("move", max(-100, min(100, vx*dt)), max(-100, min(100, vy*dt))))
        return events
