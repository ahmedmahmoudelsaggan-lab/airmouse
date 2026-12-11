# First Windows PC test

Build under test: 0.1.3. Installer: AirMouse-Setup-0.1.3.exe. Close the old app before upgrading. Confirm the sidebar shows 0.1.3. This is an unsigned prototype; real-camera reliability still requires retesting.

## 1. Install and launch

Download the installer from the chat or the successful GitHub Actions run. Run it and open AirMouse from the Start menu. Python is bundled. Report any installer warning, error or crash exactly as displayed. Do not disable Windows security protections to install it.

Pass: the app opens, the tutorial is available, the camera is initially off, and desktop control is unchecked. Confirm the UI fits your screen. Record camera model, Windows display scaling, and whether installation succeeded. Do not include serial numbers or other personal identifiers.

## 2. Camera and calibration — desktop control off

Complete the tutorial. On Overview, open the camera. Keep one hand fully visible with even lighting. If the wrong camera opens, choose a camera by name in Preferences, Save preferences, and reopen. Close other apps that may be using the camera if opening fails.

Choose Calibrate hand range. For five seconds move your hand comfortably left/right and up/down. Confirm calibration completes. Show only your left hand first after opening the camera. Confirm the green control-hand skeleton appears with just that hand; the model’s left/right label must not reject it. Keep gesture start enabled.

## 3. Practice only

Press Start practice. Extend index and middle fingers with ring and little fingers curled. Test slow and fast movement, index taps, double taps, holding index bent, and middle taps. Open all fingers to clutch; reposition and resume. Open palm then close fist to stop. Confirm your actual Windows cursor does not move in Practice mode.

Show both hands: only the left should control. Remove the left while keeping the right visible: input must pause and then stop, without switching. Repeat with Mirror preview off. Use Reassign hand while showing only your right hand to test right-handed control. Confirm the pose hint explains whether the mouse pose is detected. Confirm Open camera becomes Close camera and the opening message clears.

Record jitter, missed/false clicks, noticeable lag, uncomfortable movement and recognition failures. The practice feedback for double taps is only an approximation; actual Windows double-click behavior is checked next.

Verify practice reports Left/Right single click, same-button double-click, drag/release, scroll direction and zoom. Scrolling moves the background lines; zoom resizes the target. Map a gesture to Scroll or Zoom in Preferences before trying it.

Without pressing Start, raise only the selected hand’s index and trace a circle parallel to your desk in 1–2 seconds. Watch the hint progress from “Index recognized” to circle-motion feedback, then confirm “Start gesture detected”. Record the exact hint if it fails. Open the palm, then close the fist within 2 seconds; confirm “Stop gesture detected”. These checks require a real camera; synthetic tests alone cannot validate recognition accuracy.

## 4. Desktop control — only after practice works

Keep a physical mouse and keyboard available. Enable Control my Windows desktop and start. First test Ctrl+Alt+X stops input; resume deliberately. Use a blank document or disposable local test folder for clicks, right-clicks, double-clicks, text-selection dragging and scrolling. Test pinch mode separately. Remapped zoom sends Ctrl+wheel and depends on application support.

## 5. Release and recovery

During a harmless text-selection drag, open your palm and confirm release. Repeat with the hand leaving the frame, then camera disconnection. Confirm no button remains held and sustained tracking loss requires deliberate restart; a brief dropout pauses and reanchors. Verify stop shortcuts while another app has focus, app close, camera reopen and desktop control off after relaunch.

## Result template

- Stage tested:
- Camera name shown in Preferences:
- Display resolution and scaling:
- Expected result:
- Actual result / exact error:
- Steps to reproduce:
- Screenshot if useful (avoid private documents or camera backgrounds):

Mark results only after they are actually observed. Installer execution, camera operation and input reliability are not considered validated merely because the build passed.
