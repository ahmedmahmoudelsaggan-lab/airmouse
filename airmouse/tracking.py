"""Camera frames remain in memory; the worker publishes only its latest frame."""
import math
import threading
import time
from .core import Sample


def finger_angle(a, b, c):
    u, v = [a[i]-b[i] for i in range(3)], [c[i]-b[i] for i in range(3)]
    denominator = math.sqrt(sum(x*x for x in u)*sum(x*x for x in v))
    return math.degrees(math.acos(max(-1, min(1, sum(x*y for x, y in zip(u, v))/max(1e-9, denominator)))))


def extract(landmarks, t, settings):
    p = [(v.x, v.y, v.z) for v in landmarks]
    extended = [finger_angle(p[a], p[b], p[c]) > settings.finger_angle for a,b,c in [(1,2,4),(5,6,8),(9,10,12),(13,14,16),(17,18,20)]]
    size = max(.01, math.dist(p[0], p[9]))
    pinch = math.dist(p[4], p[8])/size < settings.pinch_threshold
    # Palm anchor is less affected by finger tapping than the fingertip.
    x = sum(p[i][0] for i in (0,5,9,13,17))/5
    y = sum(p[i][1] for i in (0,5,9,13,17))/5
    return Sample(t, x, y, *extended[1:], extended[0], pinch, p[8][0], p[8][2], p[8][1])


class HandSelector:
    """Assign the hand shown alone, then track its position and learned label.

    Labels are learned from the user's selection, not assumed anatomical: some
    camera drivers already mirror their output before our preview transform.
    """
    def __init__(self):
        self.position = None
        self.last_seen = None
        self.label = None
        self.assigned = False
        self.message = "Show only your control hand to assign it."

    def update(self, result, now):
        hands = result.multi_hand_landmarks or []
        labels = result.multi_handedness or []
        positions = [(h.landmark[0].x,h.landmark[0].y) for h in hands]
        def label(i):
            if i < len(labels) and labels[i].classification:
                c = labels[i].classification[0]
                return c.label if c.score >= .7 else None
            return None
        if not hands:
            self.message = "No hand detected — show your assigned hand."
            return None
        if not self.assigned:
            if len(hands) != 1:
                self.message = "Show only your control hand first; then you can show both."
                return None
            selected = 0  # Never reject a sole detected hand using a handedness label.
            self.assigned = True
        elif self.last_seen is not None and now-self.last_seen <= .5:
            ranked = sorted((math.dist(self.position,p),i) for i,p in enumerate(positions))
            if ranked[0][0] > .18 or (len(ranked)>1 and ranked[1][0]-ranked[0][0] < .05):
                self.message = "Control hand unclear — separate your hands."
                return None
            selected = ranked[0][1]
            # Do not follow the other, confidently labelled hand after disappearance.
            if self.label and label(selected) and label(selected) != self.label and len(hands)==1 and ranked[0][0]>.06:
                self.message = "Assigned hand missing. Show it again or choose Reassign hand."
                return None
        else:
            matches = [i for i in range(len(hands)) if self.label and label(i)==self.label]
            if len(matches)!=1:
                self.message = "Show your assigned hand, or choose Reassign hand with just that hand visible."
                return None
            selected = matches[0]
        self.position = positions[selected]
        self.last_seen = now
        if self.label is None:
            self.label = label(selected)
        self.message = "Control hand assigned" + (" — other hand ignored" if len(hands)>1 else " — one hand is enough")
        return selected


class CameraWorker(threading.Thread):
    def __init__(self, settings):
        super().__init__(daemon=True)
        self.settings = settings
        self.quit = threading.Event()
        self.lock = threading.Lock()
        self.latest = None
        self.error = ""
        self.reset_selection = threading.Event()

    def read(self):
        with self.lock:
            return self.latest, self.error

    def run(self):
        cap = None
        try:
            import cv2
            import mediapipe as mp
            import sys
            cap = cv2.VideoCapture(self.settings.camera, cv2.CAP_DSHOW if sys.platform == "win32" else cv2.CAP_ANY)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
            cap.set(cv2.CAP_PROP_FPS, 30)
            if not cap.isOpened():
                raise RuntimeError("Camera could not open. Check Windows camera permissions, close other camera apps, or choose another camera in Preferences.")
            selector = HandSelector()
            with mp.solutions.hands.Hands(max_num_hands=2, model_complexity=1, min_detection_confidence=.5, min_tracking_confidence=.5) as hands:
                while not self.quit.is_set():
                    ok, frame = cap.read()
                    if not ok:
                        raise RuntimeError("Camera disconnected or stopped delivering frames.")
                    if self.settings.mirror:
                        frame = cv2.flip(frame, 1)
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    result = hands.process(rgb)
                    now = time.monotonic()
                    sample = None
                    detected = result.multi_hand_landmarks or []
                    if self.reset_selection.is_set():
                        selector = HandSelector()
                        self.reset_selection.clear()
                    selected = selector.update(result, now)
                    for i, detected_hand in enumerate(detected):
                        style = mp.solutions.drawing_utils.DrawingSpec(color=(140,232,195) if i==selected else (110,110,110),thickness=2,circle_radius=2)
                        mp.solutions.drawing_utils.draw_landmarks(rgb, detected_hand, mp.solutions.hands.HAND_CONNECTIONS,style,style)
                    if selected is not None and selected < len(detected):
                        hand = detected[selected]
                        sample = extract(hand.landmark, now, self.settings)
                    with self.lock:
                        self.latest = (now, sample, rgb, len(detected), selector.message)
        except Exception as exc:
            with self.lock:
                self.error = str(exc)
        finally:
            if cap is not None:
                cap.release()
