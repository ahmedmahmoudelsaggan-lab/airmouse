# Prototype validation — 2026-12-10

Environment: Linux, Python 3.12.14. This is not Windows hardware certification.

- `python -m pytest -q`: **23 passed**. Includes gesture transitions, configuration, offscreen UI gates and mocked output/watchdog behavior.
- `pip check`: no broken requirements.
- `python -m compileall -q airmouse`: successful.
- MediaPipe Hands lite model initialized from installed package and processed a 640×480 blank RGB frame; zero hands detected as expected.
- Qt control view rendered offscreen and saved to `docs/prototype.png`; inspected for layout. Camera was off.
- Local Git commit created; no real desktop input injected during tests.

Not run: real camera recognition, Windows input/shortcuts, installer execution, lower-end hardware performance or independent security review.

At initial validation, GitHub repository creation and upload were pending. The user has since supplied `ahmedmahmoudelsaggan-lab/airmouse`. No credentials are stored in the project. Local checks and the Windows CI result are recorded separately below.

## Visual refresh

- Rendered Overview, Tutorial and Preferences at 1280×900 and checked the Overview at 1040×760. The smaller overview scrolls while session controls remain visible.
- Added UI tests for sidebar navigation, stop availability and non-overlapping camera controls at the smaller size.
- Existing Windows CI failed during checkout before compilation. The ref-based retry exposed a SHA-1/SHA-256 object-format mismatch. The workflow now sets GIT_DEFAULT_HASH=sha256 to match the repository.
- Icon concept is bundled as package data and passed to PyInstaller; Inno Setup consumes its generated Windows icon. Windows packaging succeeded in run 48572730440.

## Windows build — successful

- [GitHub Actions run 48572730440](https://github.com/ahmedmahmoudelsaggan-lab/airmouse/actions/runs/48572730440), source commit `49205c3b22c1bf2d0094ec9b0a4f6d668e50f709764d2d2c939d08a868a42bef`.
- Windows Server 2025 hosted runner, Python 3.12.10: **23 tests passed**.
- PyInstaller successfully built the application; Inno Setup compiled `AirMouse-Setup-0.1.0.exe`.
- Artifact `AirMouse-Windows-prototype`, ID `16417049293`, ZIP size 187,843,488 bytes.
- Artifact SHA-256: `6bda4f7b130241f748cc6069a32ac1442fcb1ab7c7fd417ef0569b2353f28e4c`.
- The build emitted warnings about optional MediaPipe converter imports, hidden modules and Windows API-set DLL resolution. Successful compilation does not prove all runtime dependencies; packaged-app launch and clean-machine validation are still required.
- No installer execution or real camera/mouse injection was performed in CI. Builds remain unsigned prototypes.

## 0.1.1 regression update

43 automated checks pass on Linux, including camera state transitions, stale frames, brief and sustained hand loss, calibration deadlines, practice movement, camera selection and output failure recovery. The source smoke test loads Qt, camera enumeration and the full MediaPipe hand model. The Windows build also runs that smoke test against the packaged executable.

Synthetic mirrored-hand tests verify pose symmetry; they do not prove right-hand detection accuracy on a physical camera. Real Windows camera selection, hand tracking, input and upgrade behavior remain user retest items in PC_TESTING.md.

Windows run [48655094686](https://github.com/ahmedmahmoudelsaggan-lab/airmouse/actions/runs/48655094686) succeeded on 2026-12-10: all 43 tests passed and the packaged executable smoke test passed for Qt, named camera enumeration and the full hand model. The installer is AirMouse-Setup-0.1.1.exe. Artifact ZIP SHA-256: `11abea32d3beadf5824a1cebe1c79f79751aa675935b03f15a337317e3adc9bc`. The initial attempt caught missing camera-enumeration DLLs; a PyInstaller hook now bundles the adjacent Windows libraries. No physical camera is attached to the CI runner.

## 0.1.2 regression update

53 checks pass in Linux development, including gesture-only start/stop through the UI session, intermediate finger closure during stop, initial pointing before a circle, click/drag/scroll/zoom feedback, left/right hand selection with mirror correction, low-confidence rejection and upgrade preferences. The source application smoke test passes. Tests use synthetic samples and mocked handedness; they do not establish real-camera gesture accuracy or physical handedness classification. Windows packaging and hardware retest are separate checks.

Windows run [48785103005](https://github.com/ahmedmahmoudelsaggan-lab/airmouse/actions/runs/48785103005) succeeded on 2026-12-11. All 53 tests passed, as did the packaged Qt/camera-enumeration/full-hand-model self-test. Installer: `AirMouse-Setup-0.1.2.exe`. Artifact ZIP SHA-256: `d57185db086391f903738b057d5b3cd23ea93174dded7a4d2fde81f8900a426f`. Gesture accuracy and anatomical hand classification on the user’s camera remain unverified.

## 0.1.3 corrective regression checks

The user reported that 0.1.2 rejected a sole detected hand and still failed to start from the circle gesture. Earlier synthetic tests did not prove real-camera reliability. The corrected implementation assigns the hand shown alone without anatomical-label rejection and recognizes projected fingertip motion with constant wrist-relative depth. 59 automated checks pass locally. Real-camera accuracy remains unverified; use PC_TESTING.md and report the live recognition hint on failure.

Windows run [48790669170](https://github.com/ahmedmahmoudelsaggan-lab/airmouse/actions/runs/48790669170) succeeded on 2026-12-11: 59 tests passed and the packaged Qt/camera-enumeration/full-hand-model check passed. Installer: `AirMouse-Setup-0.1.3.exe`. Artifact ZIP SHA-256: `4b629ce7c9ab1d9857d2ca05cbb6534bd5b1760e60066a22a25bfa78abf1980d`. This does not validate real-camera recognition.
