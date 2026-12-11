# AirMouse technology and delivery stack

AirMouse is **native installable Windows desktop software**. It is not a website, Electron shell or browser extension. Its current UI uses Qt Widgets through Python's PySide6 bindings. Qt can produce polished interfaces; the first prototype's plain appearance was a design implementation choice, not a framework restriction.

## Direct runtime components

| Component | Version | Purpose |
|---|---|---|
| Python | 3.12 for builds; project permits 3.11–3.12 | Application language and runtime, bundled for end users |
| PySide6 / Qt Widgets | 6.8.3 | Native desktop window, controls, layouts, event loop, Qt stylesheet theme |
| QtGui / QPainter | Included with PySide6 | Camera display, practice cursor, vector gesture illustration and icon |
| MediaPipe | 0.10.21 | Local hand detection and 21-point landmark estimation; packaged models |
| OpenCV (`opencv-contrib-python`) | 4.11.0.86 | Webcam capture and frame conversion; Windows DirectShow backend |
| cv2-enumerate-cameras | 1.4.0 | Named camera discovery using the same capture backend |
| pynput | 1.8.1, Windows only | Native mouse/keyboard events and global start/stop shortcuts |
| Python standard library | Bundled Python version | Dataclasses, JSON settings, paths, time, math, threading and synchronization |

## Build, installation and validation

| Component | Version / policy | Purpose |
|---|---|---|
| setuptools | >=75 in build metadata | Python package build and asset inclusion |
| pip / venv | Build machine's Python tools | Isolated development/build environment and dependency installation |
| PyInstaller | 6.12.0 | Packages the program, Python, libraries, model files and icon as a Windows application |
| Inno Setup | 6 | Creates `AirMouse-Setup-0.1.3.exe`, per-user install, Start menu entry, optional desktop shortcut and uninstaller |
| PowerShell | Windows build environment | Runs `scripts/build.ps1` |
| pytest | 8.3.5 | Gesture logic, configuration, OS-adapter mocks and UI tests |
| Git | Repository version control | Source history; never package local credentials or recordings |
| GitHub Actions | Windows hosted runner | Build automation and downloadable installer artifact |
| actions/checkout | v4 | Source retrieval |
| actions/setup-python | v5 | Python 3.12 provisioning |
| actions/upload-artifact | v4 | Installer artifact upload |
| Chocolatey | Hosted-runner tool | Installs Inno Setup during CI |
| OpenAI image generation | Design-time only | Generated the prototype icon concept; not required by or shipped as a service in the app |
| GitHub plugin / GitHub CLI (`gh`) | Development tools only | Repository inspection, uploads and CI investigation; not shipped in the app |

## Transitive dependencies

PySide6 installs Shiboken6 and Qt Essentials/Addons. MediaPipe brings NumPy, protobuf, flatbuffers, absl-py, attrs, JAX/JAXLIB, Matplotlib and SoundDevice, among others. Pillow is installed transitively and PyInstaller uses it to convert the PNG icon into Windows ICO format during packaging. JAX and SoundDevice are dependency baggage in the current MediaPipe distribution; AirMouse does not implement a JAX training pipeline or audio capture.

`dependencies-linux-reference.txt` records every installed distribution and version in the validated Linux development environment. **It is an inventory, not a Windows lockfile.** Windows also installs pynput and its platform dependencies and PyInstaller's Windows dependencies. A locked, audited Windows release environment, license notices and a software bill of materials are release tasks; direct pinning alone is not a complete lock.

## Architecture

- `core.py`: deterministic gesture-to-action state machine; no GUI or OS dependencies.
- `tracking.py`: local camera worker and MediaPipe landmark extraction.
- `output.py`: Windows input adapter and independent release watchdog.
- `app.py`: lifecycle, calibration, settings and event wiring.
- `design.py`: visual system, sidebar, camera view, tutorial, preferences and roadmap screens.
- `config.py`: validated local preferences.
- `assets/airmouse.png`: generated icon concept used as the current prototype icon.

No cloud inference, paid API, account, web server or database is required at runtime. Package installation uses the network; camera processing does not.

## Installer status

End-user delivery is a Windows `.exe` installer, not a requirement to install Python or run source commands. The installer recipe is implemented and bundles the dependencies. The first CI attempts failed at checkout because the trigger commit identifier could not be resolved, before compilation. The repository uses SHA-256 Git objects; the workflow now initializes a matching checkout and resolves the triggering branch/PR ref. The revised Windows run succeeded, with 23 tests passing and a compiled installer artifact. Installer execution and real-camera control still require validation on Windows.

The current installer is unsigned. Code signing, clean-machine install/uninstall testing, upgrade behavior and dependency/license review are required before a general release. A downloadable prototype installer now exists in [run 48572730440](https://github.com/ahmedmahmoudelsaggan-lab/airmouse/actions/runs/48572730440); installation and camera operation still require Windows validation.

The exact distributions reported by the successful Windows install step are recorded in `dependencies-windows-build.txt`. This is build provenance, not a hashed dependency lock or a guarantee that every installed distribution is bundled in the executable.
