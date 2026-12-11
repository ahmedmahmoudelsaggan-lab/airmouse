# Change history

## 0.1.3 — 2026-12-11
- Corrected the 0.1.2 sole-hand rejection: show the control hand alone to assign it without a handedness-confidence filter. Track the assignment when another hand enters; show selected landmarks in green and others in gray. Added Reassign hand.
- Recognize the visible fingertip circle, retaining relative depth only as fallback; tolerate a brief finger-pose classification dropout.
- Show live start-recognition hints and clear stale manual-start notices on gesture start/stop.
- Added regression cases for reversed/uncertain hand labels, second-hand entry, overlap, selected-hand disappearance, projected circles with constant wrist-relative depth, and rejection of lines/jitter.
- Hardware recognition remains unverified; prior synthetic tests did not establish physical-camera reliability.

## 0.1.2 — 2026-12-11
- Added visible practice action history, completed single/double clicks, drag/release, scrolling and zoom previews, and start/stop feedback.
- Enabled circle-to-start by default with an accessible preference; recognition now tolerates an initial pointing pause.
- Made palm-to-fist stop tolerate thumb-angle noise and intermediate finger-closing poses, with a two-second completion window.
- Added anatomical Left/Right hand selection (Left default), including mirror correction; the unselected hand never takes over.
- Added regression coverage for gesture activation, hand selection, preference migration and practice feedback.

## 0.1.1 — 2026-12-10
- Fixed camera open/close state, stale opening notices and competing status updates.
- Made calibration finish on a timer, including missing-frame failure cases.
- Added a dedicated Start practice action, pose guidance and tracking-loss recovery without cursor jumps.
- Switched to the full hand model with a lower detection threshold; either hand is accepted, with one controlling hand at a time. Real-camera retesting remains required.
- Replaced camera numbers with named-device discovery and refresh; simplified preferences with explained sliders and optional advanced controls.
- Added camera/session and mirrored-pose regressions, plus a packaged Windows smoke test.

## Interface and delivery updates
- Redesigned the Qt interface with graphite/mint styling, sidebar navigation, guided setup cards, an illustrated tutorial and grouped preferences.
- Kept a stop-control button accessible across screens; made the overview scroll at smaller window sizes.
- Added an app-icon concept and wired icon/assets into app and Windows packaging.
- Added technology/dependency documentation and a complete Claude Code design handoff.
- Changed Windows CI checkout to resolve the triggering branch/PR ref and initialize SHA-256 Git objects to match the repository.
- Populated the user-created public GitHub repository with a clearer project overview, setup instructions and interface preview.
- Expanded `.gitignore` for caches, local credentials, recordings and generated files; retained build recipes.
- Added consistent cross-platform line-ending rules and removed outdated repository-creation blockers from documentation.

## 0.1.0 — 2026-12-10
- Recorded the agreed Windows product specification and requested future features.
- Added local MediaPipe tracking, relative cursor engine with acceleration and configurable tap/pinch actions.
- Added clutch, stop sequence, experimental start circle, tracking-loss release and independent output watchdog.
- Added desktop UI, tutorial, practice mode, range calibration, settings persistence and privacy/roadmap panel.
- Added automated state-machine/UI checks and Windows packaging/installer workflow.
- Pending: real Windows camera/input testing, installer validation.
