# Prototype validation — 2026-12-10

Environment: Linux, Python 3.12.14. This is not Windows hardware certification.

- `python -m pytest -q`: **23 passed**. Includes gesture transitions, configuration, offscreen UI gates and mocked output/watchdog behavior.
- `pip check`: no broken requirements.
- `python -m compileall -q airmouse`: successful.
- MediaPipe Hands lite model initialized from installed package and processed a 640×480 blank RGB frame; zero hands detected as expected.
- Qt control view rendered offscreen and saved to `docs/prototype.png`; inspected for layout. Camera was off.
- Local Git commit created; no real desktop input injected during tests.

Not run: real camera recognition, Windows input/shortcuts, Windows packaging workflow, installer execution, lower-end hardware performance or independent security review.

At initial validation, GitHub repository creation and upload were pending. The user has since supplied `ahmedmahmoudelsaggan-lab/airmouse`. No credentials are stored in the project. This report records local prototype checks, not a Windows CI result.

## Visual refresh

- Rendered Overview, Tutorial and Preferences at 1280×900 and checked the Overview at 1040×760. The smaller overview scrolls while session controls remain visible.
- Added UI tests for sidebar navigation, stop availability and non-overlapping camera controls at the smaller size.
- Existing Windows CI failed during checkout before compilation. The ref-based retry exposed a SHA-1/SHA-256 object-format mismatch. The workflow now sets GIT_DEFAULT_HASH=sha256 to match the repository.
- Icon concept is bundled as package data and passed to PyInstaller; Inno Setup consumes its generated Windows icon. Windows packaging remains unverified until CI succeeds.
