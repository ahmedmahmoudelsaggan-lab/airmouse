# Design handoff for Claude Code or another designer

Copy the brief below into Claude Code with access to this repository. If you use a design-only model, ask for the same screens, assets and specifications; implementation can be integrated later.

## Brief to paste

You are redesigning AirMouse, a native Windows 11 application that turns a webcam and one hand into a relative mouse. The name is provisional. Make it polished, approachable and easy for nontechnical users to install, learn and use. Work in the existing public repository: https://github.com/ahmedmahmoudelsaggan-lab/airmouse

Read README.md, docs/SPEC.md, docs/ROADMAP.md, docs/TECH_STACK.md, airmouse/design.py and airmouse/app.py before editing. Use Python 3.12 + PySide6 6.8.3 / Qt Widgets. Do not deliver only a React website or silently replace the desktop framework. You may propose Qt Quick/QML separately if it materially improves the experience; quantify migration cost before implementing a replacement.

Design direction: refined desktop utility, clear hierarchy, generous spacing, graphite surfaces with a controlled mint accent, readable typography and restrained motion. Suggest a distinct alternate direction if you have a stronger idea. Avoid a dense settings dashboard, fake camera footage, fake latency/accuracy numbers and nonfunctional decoration presented as controls.

Required screens: overview/control, first-run camera setup, guided calibration, replayable gesture tutorial, practice, configurable gesture actions, preferences, camera error/recovery and desktop-input active/paused/stopped states. The current app implements guided range calibration within the overview; a dedicated wizard is a design proposal, not a delivered feature yet.

Preserve all existing behavior: relative cursor acceleration, tap/pinch clicks, double taps, drag/release, open-palm clutch, palm-then-fist stop, experimental desk-parallel circle start, remapping, local-only processing, fail-safe release, keyboard stop and neutral rearming. Do not modify core.py, tracking.py or output.py for visual reasons. Desktop control must remain off at launch and gated by setup. Keep stop available and visually clear on every live-control screen. No fake live status. Do not upload or record camera images.

Deliver the following:

1. Working PySide6 source on a feature branch or as a patch/PR, with focused presentation changes and unchanged input-safety semantics.
2. PNG screenshots of the actual rendered app, not only aspirational mockups: overview, setup/calibration, tutorial, preferences, error and active-control states. Clearly mark mocked states.
3. A design specification with exact colors, typography, spacing, component sizes, corner radii, hover/pressed/disabled/focus states, and transitions. Check contrast, keyboard navigation, Windows scaling 100–200%, and 1366×768 and 1920×1080 displays. Scroll rather than clip at small sizes.
4. Original editable SVG icon source; transparent 1024×1024 PNG; a Windows ICO containing 16, 24, 32, 48, 64, 128 and 256 px sizes; optional monochrome tray version. Test the silhouette at 16/24 px. Supply asset/font licensing and provenance. Avoid embedded words so the product can be renamed.
5. All used assets in the repo, offline-capable. Prefer system fonts; include redistribution licenses if bundling fonts. No paid remote fonts or CDN dependencies.
6. Updated packaging rules for those assets, and a successful Windows installer artifact when Windows CI is available. Do not send just HTML/CSS or just a screenshot as the software deliverable.
7. A concise change list, tests run, accessibility notes, open issues and any behavior you could not verify.

Run the existing tests and add only meaningful UI interaction/layout tests. Keep this a local installable desktop product; no accounts, analytics or cloud inference. Do not commit secrets, recordings, dependencies, build folders or personal training data.

## What I need back to integrate the work

Best: a GitHub branch/PR URL with the source and assets. Alternatively: a ZIP of source changes, design specifications, icons and screenshots. Screenshots alone are enough to discuss a design direction, but not to ship it. React/Figma-only outputs require a separate Qt implementation step.
