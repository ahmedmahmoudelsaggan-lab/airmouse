# Prototype validation — 2026-12-10

Environment: Linux, Python 3.12.14. This is not Windows hardware certification.

- `python -m pytest -q`: **21 passed**. Includes gesture transitions, configuration, offscreen UI gates and mocked output/watchdog behavior.
- `pip check`: no broken requirements.
- `python -m compileall -q airmouse`: successful.
- MediaPipe Hands lite model initialized from installed package and processed a 640×480 blank RGB frame; zero hands detected as expected.
- Qt control view rendered offscreen and saved to `docs/prototype.png`; inspected for layout. Camera was off.
- Local Git commit created; no real desktop input injected during tests.

Not run: real camera recognition, Windows input/shortcuts, Windows packaging workflow, installer execution, lower-end hardware performance or independent security review.

At initial validation, GitHub repository creation and upload were pending. The user has since supplied `ahmedmahmoudelsaggan-lab/airmouse`. No credentials are stored in the project. This report records local prototype checks, not a Windows CI result.
