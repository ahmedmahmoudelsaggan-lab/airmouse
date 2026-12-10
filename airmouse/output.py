"""OS adapter with independent release watchdog. Imported only for desktop mode."""
import threading
import time


class DesktopOutput:
    def __init__(self):
        import sys
        if sys.platform != "win32":
            raise RuntimeError("Desktop control is supported on Windows only. Practice mode works here.")
        from pynput.mouse import Controller, Button
        from pynput.keyboard import Controller as Keyboard, Key
        self.mouse, self.keyboard = Controller(), Keyboard()
        self.buttons = {"left": Button.left, "right": Button.right}
        self.ctrl = Key.ctrl
        self.held = set()
        self.lock = threading.RLock()
        self.closed = threading.Event()
        self.last_beat = time.monotonic()
        self.remainder = [0., 0.]
        self.timed_out = False
        threading.Thread(target=self._watch, daemon=True).start()

    def _watch(self):
        while not self.closed.wait(.1):
            with self.lock:
                if time.monotonic()-self.last_beat > .5:
                    self.release()
                    self.timed_out = True

    def release(self):
        with self.lock:
            for button in tuple(self.held):
                self.mouse.release(self.buttons[button])
                self.held.discard(button)
            self.remainder = [0., 0.]

    def send(self, events):
        with self.lock:
            if self.timed_out:
                raise RuntimeError("Control paused after an input timeout. Turn desktop control off and on to resume.")
            self.last_beat = time.monotonic()
            for event in events:
                kind, *args = event
                if kind == "move":
                    values = [args[i]+self.remainder[i] for i in range(2)]
                    pixels = [int(v) for v in values]
                    self.remainder = [values[i]-pixels[i] for i in range(2)]
                    self.mouse.move(*pixels)
                elif kind == "down":
                    self.held.add(args[0])
                    self.mouse.press(self.buttons[args[0]])
                elif kind == "up":
                    self.mouse.release(self.buttons[args[0]])
                    self.held.discard(args[0])
                elif kind == "scroll":
                    self.mouse.scroll(0, args[0])
                elif kind == "zoom":
                    self.keyboard.press(self.ctrl)
                    try:
                        self.mouse.scroll(0, args[0])
                    finally:
                        self.keyboard.release(self.ctrl)

    def close(self):
        self.closed.set()
        self.release()
