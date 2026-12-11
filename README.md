# AirMouse

Control your Windows cursor with your hand and a webcam.

AirMouse is a local-first Windows desktop prototype for relative mouse movement, finger-tap or pinch clicks, dragging, scrolling and application-supported zoom. It includes configurable gestures, a replayable tutorial, a practice cursor and guided movement-range calibration.

**Working name · version 0.1.3 · Windows 11 x64 target.** **Prototype: initial Windows user testing exposed camera/session problems; 0.1.3 addresses these and requires hardware retesting.**

![AirMouse prototype interface](docs/gui-overview-v2.png)

## Features

- Relative hand movement with adjustable acceleration, sensitivity and smoothing.
- Index/middle finger taps for left/right clicks, double taps and hold-to-drag; optional pinch mode.
- Open-palm clutch to reposition, palm-to-fist stop, and start/stop keyboard shortcuts.
- Remappable built-in actions and an experimental desk-parallel start circle.
- Local camera processing with no footage recording, uploads or telemetry.
- Practice feedback for single/double clicks, holds, drags, scrolling, zoom, start and stop; a tutorial before desktop control.

## Install the Windows app

The end-user delivery is **AirMouse-Setup-0.1.3.exe**. It bundles Python, the libraries and hand-tracking models; users do not need to install Python or use a terminal.

The latest successful [Windows build](https://github.com/ahmedmahmoudelsaggan-lab/airmouse/actions/workflows/windows.yml) provides the `AirMouse-Windows-prototype` artifact. Open that run and download the artifact. Extract the ZIP, run the setup executable, and launch AirMouse from the Start menu. Setup installs for the current user and includes an uninstaller and an optional desktop shortcut.

A successful build is not hardware certification: the prototype still needs real-camera and clean-machine Windows testing. Build and validation status is tracked in [VALIDATION.md](docs/VALIDATION.md).

## Run from source (developers)

Clone this repository into `D:\airmouse`, or extract the source there. Development setup requires **64-bit Python 3.12**; the packaged installer bundles Python and models so end users will not need it.

```powershell
git clone https://github.com/ahmedmahmoudelsaggan-lab/airmouse.git D:\airmouse
cd D:\airmouse
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e .
.\.venv\Scripts\python.exe -m airmouse
```

Installation downloads dependencies; camera processing at runtime stays local. Models ship inside the MediaPipe package; the app has no network client, analytics, video recording or telemetry. No administrator privileges or elevated input injection.

1. Complete the built-in tutorial.
2. Choose your camera by name in Preferences, Save preferences, then Open camera.
3. Calibrate your comfortable horizontal and vertical movement range for five seconds.
4. Show only your intended control hand first (left by default). It is assigned without trusting camera handedness labels. You can then show both hands. Use Reassign hand to change it. Start practice or use the index-circle gesture.
5. Enable Windows desktop control and press **Ctrl + Alt + S**. **Ctrl + Alt + X** stops.

## Controls

| Gesture | Default action |
|---|---|
| Index + middle extended, ring + little curled | Relative cursor movement with acceleration |
| Bend index, then release | Left click; two taps give Windows double-click |
| Hold index bent | Hold left button / drag |
| Bend middle, then release | Right click |
| All fingers open | Release buttons and clutch; reposition without moving cursor |
| Return to mouse pose | Resume at the new hand position, without cursor jump |
| Open palm then fist within 2 s | Stop |
| Pinch (optional click mode) | Click / hold to drag |
| Gesture mapped to Scroll or Zoom, then vertical movement | Wheel or Ctrl + wheel |
| Index-only desk-parallel circle (enabled by default) | Start |

Gesture mappings offer left, right, scroll, zoom or none. Pinch mode defaults to left-click; finger mode defaults to left/right. A gesture mapped to scrolling replaces that gesture's click action. Simultaneous scroll and zoom mappings are allowed but not recommended. Only the assigned hand controls the cursor; show it alone first, then the other hand can appear. Camera left/right labels are learned from that assignment, not assumed anatomical. Ambiguous crossings pause tracking. Camera loss, loss of the selected hand, ambiguous hand labels, large tracking jumps, stale frames and shutdown release held mouse buttons. Brief tracking loss pauses and reanchors; sustained loss requires deliberate restart. Desktop control is always disabled at launch. The app must remain open; minimize it to keep controlling.

## Build an installer

On Windows, install Python 3.12 and Inno Setup 6, then run:

```powershell
powershell -File scripts\build.ps1
```

This runs tests, packages the app with PyInstaller and generates `dist\installer\AirMouse-Setup-0.1.3.exe`. A GitHub Actions workflow performs the same build on Windows. Check the repository’s [Actions page](https://github.com/ahmedmahmoudelsaggan-lab/airmouse/actions) for build status and installer artifacts from successful Windows runs. A build artifact still requires real Windows camera/input testing before release. No installer executable has been validated on the development machine. Builds are unsigned until code signing is configured.

## Test and review

```sh
python -m pip install -e '.[dev]'
python -m pytest -q
```

The pure gesture engine can be reviewed independently in `airmouse/core.py`; camera extraction in `tracking.py`; OS input and watchdog in `output.py`; UI in `app.py`. Linux supports practice/UI verification only. See [specification](docs/SPEC.md), [backlog](docs/ROADMAP.md), [review guide](docs/REVIEW.md) and [change history](CHANGELOG.md).

## Current limits

- Webcam geometry matters. Calibration tunes movement gain; it does **not** recover arbitrary camera rotation or make every placement equivalent.
- Finger taps are inferred from joint angles, not physical contact. Circle recognition uses the visible fingertip loop, with estimated depth as a fallback; it cannot certify the desk plane from a single camera and requires hardware testing. Gesture start is enabled by default in 0.1.3 and can be disabled in Preferences.
- Camera selection lists device names; standard Windows DirectShow camera capture is required. Insta360 Link support depends on its driver and has not been tested.
- Standard Windows 11 x64 is the initial target. ARM, older Windows, low-end hardware, multiple monitors and DPI combinations need validation. No claim that this runs on every PC.
- Existing mouse/keyboard accessibility settings affect behavior. App zoom support varies. Elevated windows may reject normal-privilege input.
- Dependency versions are pinned at the direct level; a fully locked, audited release dependency set and license notices remain release gates.
- Settings are stored in `%LOCALAPPDATA%\AirMouse\settings.json`; there is no gesture training or macro execution yet.

## Development status and future work

See the [roadmap](docs/ROADMAP.md) for release gates and requested future features: custom recorded gestures, local recognition training, command and PC-action recording, two-hand control, typing, improved camera calibration and potential rebranding.

Validation results: [Automated checks and remaining hardware work](docs/VALIDATION.md). Source, tests, build recipes and documentation belong in Git; local settings, credentials, recordings and generated installers do not. The `.gitignore` reflects that policy. No software license has been selected yet.

## Design and technical reference

- [Technology stack and packaging](docs/TECH_STACK.md)
- [Windows build dependency inventory](docs/dependencies-windows-build.txt) · [Linux development inventory](docs/dependencies-linux-reference.txt)
- [Claude Code / designer handoff brief](docs/DESIGN_HANDOFF.md)
- [Tutorial preview](docs/gui-tutorial-v2.png) · [Preferences preview](docs/gui-settings-v2.png)

The prototype icon is an AI-generated concept, bundled locally. It is not yet a finalized editable vector identity.
