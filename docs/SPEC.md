# Agreed product specification

## Product and audience
An installable Windows application for using a webcam and one hand as a relative mouse. Working name AirMouse; retain the ability to rename before release. User development checkout: D:\airmouse. Initial testing targets Windows 11; establish requirements using representative lower-end hardware.

## Confirmed interaction
- Relative palm movement with configurable speed-dependent acceleration, smoothing and sensitivity.
- Index and middle extended, ring and little partially curled form the mouse pose. Tap index for left click, middle for right click. Two taps double-click; holding index bent drags.
- Optional thumb/index pinch click and hold-to-drag mode.
- All fingers extended clutches immediately, releases held buttons, and lets the hand reposition. Resume without jumping when the mouse pose returns.
- Open palm followed by closed fist stops fully. Implementation uses a 2-second sequence window, adjustable in a future UI if trials require it.
- Start gesture: index raised, other fingers curled; fingertip traces a horizontal circle parallel to the desk. Prototype uses approximate image-x / estimated-depth winding; enabled by default in 0.1.2 with a visible disable option; real-camera accuracy remains under validation.
- Distinct start/stop keyboard shortcuts. Current defaults Ctrl+Alt+S / Ctrl+Alt+X.
- A selected anatomical hand controls input (Left by default, Right selectable). The other hand is ignored even when both are visible; disappearance does not transfer control. Moving a held remapped gesture vertically supports scrolling and application-supported zoom.
- Configure built-in gestures and thresholds first. Record and train personal gestures later.

## Setup and privacy
Built-in or external Windows-compatible cameras, typically above the monitor. Guided setup and replayable tutorial; practice before live desktop control. Initial calibration learns comfortable movement range. Automatic orientation compensation is not delivered by this range calibration. Runtime processing remains on the PC, with no footage storage or uploads. Settings only are persisted locally.

## Delivery
GitHub repository, source history, changelog and explicit future backlog. The owner subsequently chose public visibility for the repository. Simple per-user installer with no Python prerequisite for end users. Actual installer build and camera validation are release gates. This source prototype is not a claim of completed product delivery.
