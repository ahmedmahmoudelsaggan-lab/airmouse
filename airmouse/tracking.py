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
    return Sample(t, x, y, *extended[1:], extended[0], pinch, p[8][0], p[8][2])


def select_hand(result, settings):
    """MediaPipe labels assume selfie-mirrored input; keep anatomical selection stable."""
    candidates = []
    for i, handedness in enumerate(result.multi_handedness or []):
        classification = handedness.classification[0]
        label = classification.label.lower()
        if not settings.mirror:
            label = {"left": "right", "right": "left"}.get(label, label)
        if label == settings.controlling_hand and classification.score >= .7:
            candidates.append(i)
    # Ambiguous duplicate labels must not silently switch to another hand.
    return candidates[0] if len(candidates) == 1 else None


class CameraWorker(threading.Thread):
    def __init__(self, settings):
        super().__init__(daemon=True)
        self.settings = settings
        self.quit = threading.Event()
        self.lock = threading.Lock()
        self.latest = None
        self.error = ""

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
                    for detected_hand in detected:
                        mp.solutions.drawing_utils.draw_landmarks(rgb, detected_hand, mp.solutions.hands.HAND_CONNECTIONS)
                    selected = select_hand(result, self.settings)
                    if selected is not None and selected < len(detected):
                        hand = detected[selected]
                        sample = extract(hand.landmark, now, self.settings)
                    with self.lock:
                        self.latest = (now, sample, rgb, len(detected))
        except Exception as exc:
            with self.lock:
                self.error = str(exc)
        finally:
            if cap is not None:
                cap.release()
