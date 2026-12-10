"""Enumerate friendly camera names without opening the video stream."""
import sys
import threading


def enumerate_devices():
    import cv2
    from cv2_enumerate_cameras import enumerate_cameras
    backend = cv2.CAP_DSHOW if sys.platform == "win32" else cv2.CAP_V4L2 if sys.platform.startswith("linux") else cv2.CAP_AVFOUNDATION
    return [{"index": d.index, "name": d.name or "Camera", "path": str(d.path or "")} for d in enumerate_cameras(backend)]


class CameraDiscovery(threading.Thread):
    def __init__(self):
        super().__init__(daemon=True)
        self.result = None

    def run(self):
        try:
            self.result = (enumerate_devices(), "")
        except Exception as exc:
            self.result = ([], f"Could not list cameras: {exc}")
