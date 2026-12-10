# Review and validation guide

## Boundaries
The tracking thread owns camera capture and MediaPipe. It publishes one latest frame under a lock; stale frames cannot queue unlimited input. The Qt thread owns the pure gesture engine and dispatches events. The Windows adapter holds an independent 500 ms watchdog that releases mouse buttons if UI heartbeats stop. A watchdog timeout requires desktop control to be toggled off/on. Operating system crashes or forced process termination cannot guarantee a final release; test these scenarios on Windows before release.

The application imports the OS input library only for Windows shortcuts and desktop control. Desktop control defaults off every launch and requires tutorial completion and calibration. No camera frames are saved. No network, shell, macro runner, telemetry or auto-update code is present in the application. Dependency installation and builds use the network. MediaPipe's installed package includes the model assets.

## Automated tests
State transitions, tap/down/up ordering, double taps, right-click, pinch, neutral rearming, clutch reanchoring, stop sequence, stale/missing tracking, discontinuity, acceleration, remapping, circle winding versus line rejection, persisted setting validation and first-run UI gating.

These use synthetic samples and offscreen Qt; they do not prove real gesture accuracy, native input injection or webcam support.

## Required Windows manual checks
1. Fresh user installation: no administrator prompt or Python needed; tutorial opens; camera off; desktop off.
2. Camera denied/in use/disconnected: readable recovery; no stuck keys/buttons.
3. Practice: slow precision, fast movement, two taps, right-click, hold drag, pinch mode, remapped scrolling and zoom.
4. Clutch during drag: button releases; recenter and resume without jump.
5. Palm-to-fist stop and both shortcuts with another app focused.
6. During a held click: cover camera, unplug it, show a second hand, close app, suspend PC, stall UI.
7. Start-circle false positives while naturally pointing, including different camera angles and lighting.
8. Monitor scaling 100/125/150/200%, multiple monitors, edge motion; no unbounded jump.
9. Disable internet after install; verify startup and tracking still work. Inspect network and filesystem activity.
10. Install/upgrade/uninstall; review retained settings behavior; evaluate signed release.

Have an independent reviewer examine dependencies, watchdog behavior, shortcut conflicts, Qt shutdown, frame timestamps, model assets and gesture false positives. Future macro recording requires a separate security design (sensitive fields, execution scope, cancellation and review before playback).
