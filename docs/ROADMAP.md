# Roadmap and future-feature register

Status: prototype source implemented; real-device validation pending. Never remove deferred requests silently.

## P0 — first usable release gates
- [x] Deterministic relative-pointer and gesture engine, acceleration and smoothing.
- [x] Tap/pinch, drag, double-tap, clutch, stop sequence and shortcut wiring.
- [x] Local camera pipeline, UI, practice cursor, replayable tutorial.
- [x] Guided range calibration, remapping and tuning controls.
- [x] Windows installer recipe and CI build configuration.
- [x] Create the GitHub repository (public at the owner’s request).
- [x] Upload the prototype and verify the remote files.
- [x] Build the Windows installer in GitHub Actions; 23 tests pass.
- [ ] Test installer and packaged app on clean Windows 11 x64 without Python installed.
- [ ] Validate real taps, right-click, double-click, drag and clutch across users.
- [ ] Validate hotkeys while other apps have focus; unplug camera during drag; sleep/resume.
- [ ] Validate horizontal desk-parallel circle; measure false activations before enabling by default.
- [ ] Test built-in webcam, generic USB webcam and Insta360 Link; add named device selection.
- [ ] Improve setup from observed user trials; add illustrated, action-verified tutorial steps.
- [ ] Benchmark latency, CPU, memory and accuracy on lower-end PCs; publish minimum requirements.
- [ ] Lock all transitive dependencies, audit licenses/vulnerabilities and ship third-party notices.
- [ ] Windows signing, installer upgrade/uninstall checks and safe update design.

## P1 — requested future features
- [ ] Record examples of arbitrary personal static and moving gestures.
- [ ] Train recognition locally, with preview, confidence feedback and correction.
- [ ] User-created gesture-to-command mappings beyond built-in mouse actions.
- [ ] Record PC action sequences and trigger them with one gesture; reviewable execution and cancel.
- [ ] Two-hand controls; adapt to screen size and camera/hand distance.
- [ ] Camera-based typing / text entry design.
- [ ] Automatic calibration for varied camera placement and orientation; document visibility limits.
- [ ] Configurable start/stop gestures and keyboard shortcuts.
- [ ] More gesture slots, separate scrolling and zoom gestures without replacing click mappings.
- [ ] Multi-monitor selection, DPI-aware gain and accessibility testing.
- [ ] Rename application and refresh branding before release if desired.

## Chosen tradeoffs
The first calibration estimates comfortable range, not camera extrinsics. A monocular camera cannot guarantee position-independent depth or universal touch accuracy. Custom training and macros are deliberately absent from the prototype. No arbitrary shell command mapping exists. Camera loss disables rather than automatically resuming. Two visible hands disable input to avoid ambiguous selection.
