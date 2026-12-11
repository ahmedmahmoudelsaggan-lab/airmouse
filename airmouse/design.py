"""AirMouse visual system. Presentation only; gesture and input code lives elsewhere."""
from pathlib import Path
from . import VERSION
from PySide6.QtCore import Qt, QPointF, QRectF
from PySide6.QtGui import QColor, QPainter, QPen, QPainterPath, QFont, QIcon, QPixmap
from PySide6.QtWidgets import (QWidget, QFrame, QLabel, QVBoxLayout, QHBoxLayout,
    QGridLayout, QPushButton, QStackedWidget, QButtonGroup, QScrollArea, QCheckBox,
    QProgressBar, QFormLayout, QSpinBox, QDoubleSpinBox, QComboBox, QSlider)

ASSET = Path(__file__).parent / "assets" / "airmouse.png"
MINT = "#8ce8c3"


def label(text, name="", wrap=False):
    w = QLabel(text)
    w.setObjectName(name)
    w.setWordWrap(wrap)
    return w


def card(name="card"):
    w = QFrame()
    w.setObjectName(name)
    layout = QVBoxLayout(w)
    layout.setContentsMargins(22, 20, 22, 20)
    layout.setSpacing(12)
    return w, layout


def button(text, callback, name="secondary"):
    w = QPushButton(text)
    w.setObjectName(name)
    w.setCursor(Qt.PointingHandCursor)
    w.clicked.connect(callback)
    return w


def hand(painter, rect, color=MINT):
    """Decorative vector, clearly an illustration rather than detected landmarks."""
    painter.save()
    scale = min(rect.width()/200, rect.height()/240)
    painter.translate(rect.center().x()-100*scale, rect.center().y()-120*scale)
    painter.scale(scale, scale)
    painter.setPen(QPen(QColor(color), 2.8, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    painter.setBrush(Qt.NoBrush)
    outline = QPainterPath(QPointF(61,213))
    outline.cubicTo(57,187,39,169,26,148)
    outline.cubicTo(14,129,28,117,41,130)
    outline.lineTo(62,154)
    outline.lineTo(58,51)
    outline.cubicTo(57,28,81,27,83,49)
    outline.lineTo(88,118)
    outline.lineTo(89,27)
    outline.cubicTo(90,6,114,6,115,28)
    outline.lineTo(118,118)
    outline.lineTo(121,62)
    outline.cubicTo(123,41,146,44,146,65)
    outline.lineTo(146,126)
    outline.lineTo(152,94)
    outline.cubicTo(156,75,178,82,174,101)
    outline.lineTo(166,169)
    outline.cubicTo(163,187,148,198,149,213)
    painter.drawPath(outline)
    painter.setPen(QPen(QColor("#3d685c"),1.3))
    for a,b in [((65,158),(105,177)),((105,177),(144,149)),((105,177),(97,127))]:
        painter.drawLine(QPointF(*a),QPointF(*b))
    for x,y in [(65,158),(105,177),(144,149),(97,127),(71,49),(103,27),(134,64),(162,97)]:
        painter.setBrush(QColor(color))
        painter.setPen(Qt.NoPen)
        painter.drawEllipse(QPointF(x,y),3,3)
    painter.restore()


class CameraView(QWidget):
    def __init__(self):
        super().__init__()
        self.frame = None
        self.message = "Your camera is off"
        self.setMinimumHeight(245)
        self.setObjectName("cameraView")

    def setText(self, text):
        self.frame = None
        self.message = text
        self.update()

    def setPixmap(self, pixmap):
        self.frame = pixmap
        self.update()

    def paintEvent(self, _):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(1,1,-1,-1)
        p.setBrush(QColor("#10171b"))
        p.setPen(QPen(QColor("#293a3c"),1))
        p.drawRoundedRect(r,12,12)
        if self.frame is not None:
            pixmap = self.frame.scaled(self.size(),Qt.KeepAspectRatio,Qt.SmoothTransformation)
            p.drawPixmap((self.width()-pixmap.width())//2,(self.height()-pixmap.height())//2,pixmap)
            return
        p.setPen(QPen(QColor("#1b2c2d"),1))
        for x in range(24,self.width(),26):
            for y in range(24,self.height(),26):
                p.drawPoint(x,y)
        # Tracking-corner motif, decorative only while camera is off.
        cx, cy = self.width()/2, self.height()/2-26
        p.setPen(QPen(QColor("#437569"),2))
        for sx in [-1,1]:
            for sy in [-1,1]:
                x,y=cx+sx*96,cy+sy*85
                p.drawLine(QPointF(x,y),QPointF(x-sx*17,y))
                p.drawLine(QPointF(x,y),QPointF(x,y-sy*17))
        hand(p,QRectF(cx-68,cy-85,136,162),"#719b8f")
        p.setPen(QColor("#e6eeeb"))
        p.setFont(QFont("Segoe UI",13,QFont.DemiBold))
        p.drawText(QRectF(0,self.height()-57,self.width(),24),Qt.AlignCenter,self.message)
        p.setPen(QColor("#91a59f"))
        p.setFont(QFont("Segoe UI",10))
        p.drawText(QRectF(0,self.height()-31,self.width(),20),Qt.AlignCenter,"Open your camera to see your hand here")


class GestureArt(QWidget):
    def __init__(self):
        super().__init__()
        self.setMinimumSize(240,260)
    def paintEvent(self,_):
        p=QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor("#2c393b"),1))
        p.setBrush(QColor("#152225"))
        p.drawEllipse(self.rect().center(),110,110)
        hand(p,QRectF(self.width()/2-75,self.height()/2-108,150,216))


class Pages(QStackedWidget):
    def addTab(self, widget, _title):
        return self.addWidget(widget)


def shell(w):
    w.setMinimumSize(1040,760)
    w.resize(1280,900)
    w.setWindowIcon(QIcon(str(ASSET)))
    root=QWidget()
    outer=QHBoxLayout(root)
    outer.setContentsMargins(0,0,0,0)
    outer.setSpacing(0)
    sidebar=QFrame()
    sidebar.setObjectName("sidebar")
    sidebar.setFixedWidth(206)
    rail=QVBoxLayout(sidebar)
    rail.setContentsMargins(18,28,18,22)
    rail.setSpacing(8)
    brand=QHBoxLayout()
    icon=QLabel()
    icon.setPixmap(QPixmap(str(ASSET)).scaled(38,38,Qt.KeepAspectRatio,Qt.SmoothTransformation))
    brand.addWidget(icon)
    brand.addWidget(label("AirMouse","brand"))
    brand.addStretch()
    rail.addLayout(brand)
    rail.addSpacing(7)
    rail.addWidget(label("A LITTLE MORE FREEDOM","eyebrow"))
    rail.addSpacing(30)
    rail.addWidget(label("WORKSPACE","eyebrow"))
    w.tabs=Pages()
    w.navigation=QButtonGroup(w)
    for index,(glyph,title) in enumerate([("◫","Overview"),("▷","Learn the gestures"),("≡","Preferences"),("↗","What's next")]):
        nav=button(f"{glyph}   {title}",lambda checked=False,i=index:w.tabs.setCurrentIndex(i),"nav")
        nav.setCheckable(True)
        nav.setMinimumHeight(44)
        w.navigation.addButton(nav,index)
        rail.addWidget(nav)
    w.navigation.button(0).setChecked(True)
    w.tabs.currentChanged.connect(lambda i:w.navigation.button(i).setChecked(True))
    rail.addStretch()
    rail.addWidget(button("Stop control",w.stop,"stop"))
    rail.addSpacing(12)
    note,notes=card("railNote")
    notes.setContentsMargins(14,15,14,15)
    notes.addWidget(label("On your device.","smallHeading"))
    notes.addWidget(label("Your camera stays yours.\nNo uploads. No recordings.","muted",True))
    rail.addWidget(note)
    rail.addSpacing(12)
    rail.addWidget(label(f"AirMouse  /  {VERSION} prototype","subtle"))
    outer.addWidget(sidebar)
    content=QWidget()
    area=QVBoxLayout(content)
    area.setContentsMargins(30,26,30,20)
    area.setSpacing(16)
    heading=QHBoxLayout()
    titles=QVBoxLayout()
    titles.setSpacing(5)
    titles.addWidget(label("Your hand. In control.","pageTitle"))
    titles.addWidget(label("A more natural way to move through your day.","muted"))
    heading.addLayout(titles)
    heading.addStretch()
    heading.addWidget(label("  ●  LOCAL PROCESSING  ","badge"))
    area.addLayout(heading)
    area.addWidget(w.tabs,1)
    outer.addWidget(content,1)
    w.setCentralWidget(root)


def overview(w, Practice):
    page=QWidget()
    base=QVBoxLayout(page)
    base.setContentsMargins(0,6,0,0)
    base.setSpacing(14)
    columns=QHBoxLayout()
    columns.setSpacing(18)
    columns.setContentsMargins(0,0,0,0)
    left=QVBoxLayout()
    left.setSpacing(14)
    camera,cl=card()
    title=QHBoxLayout()
    title.addWidget(label("Camera workspace","sectionTitle"))
    title.addStretch()
    w.camera_badge=label("CAMERA OFF","eyebrow")
    title.addWidget(w.camera_badge)
    cl.addLayout(title)
    w.video=CameraView()
    cl.addWidget(w.video,1)
    w.pose_hint=label("Open camera to begin.","muted",True)
    cl.addWidget(w.pose_hint)
    cl.addWidget(button("Reassign hand",w.reassign_hand,"quiet"))
    row=QHBoxLayout()
    w.open_button=button("Open camera",w.toggle_camera,"primary")
    row.addWidget(w.open_button)
    row.addStretch()
    row.addWidget(button("Calibrate hand range",w.calibrate))
    cl.addLayout(row)
    left.addWidget(camera,3)
    practice,pl=card()
    row=QHBoxLayout()
    row.addWidget(label("A space to practice","sectionTitle"))
    row.addStretch()
    w.practice_badge=label("NO DESKTOP INPUT","eyebrow")
    row.addWidget(button("Start practice",w.start_practice,"secondary"))
    pl.addLayout(row)
    pl.addWidget(w.practice_badge)
    pl.addWidget(label("Press Start practice, then move your hand in the mouse pose.","muted",True))
    w.practice=Practice()
    w.practice.setMinimumHeight(280)
    pl.addWidget(w.practice,1)
    left.addWidget(practice,2)
    columns.addLayout(left,7)
    right=QVBoxLayout()
    right.setSpacing(14)
    setup,sl=card()
    sl.addWidget(label("YOUR FIRST FLIGHT","eyebrow"))
    sl.addWidget(label("Ready when you are.","sectionTitle"))
    sl.addWidget(label("Three small steps to get comfortable.","muted",True))
    w.setup_labels=[]
    for number,title,description in [("01","Connect your camera","Keep one hand fully in view."),("02","Find your range","Calibrate comfortable movement."),("03","Learn the gestures","Try the guided walkthrough.")]:
        row=QHBoxLayout()
        n=label(number,"stepNumber")
        n.setFixedSize(34,34)
        n.setAlignment(Qt.AlignCenter)
        row.addWidget(n,0,Qt.AlignTop)
        text=QVBoxLayout()
        text.setSpacing(4)
        heading=label(title,"smallHeading")
        w.setup_labels.append(heading)
        text.addWidget(heading)
        text.addWidget(label(description,"muted",True))
        row.addLayout(text,1)
        sl.addLayout(row)
        sl.addSpacing(8)
    sl.addWidget(button("Show me how  →",lambda:w.tabs.setCurrentIndex(1),"secondary"))
    right.addWidget(setup)
    gestures,gl=card()
    gl.addWidget(label("Your everyday gestures","sectionTitle",True))
    for title,sub in [("Move","Index + middle fingers extended"),("Click & drag","Tap your index. Hold to drag."),("Recenter","Open your palm. Move. Resume.")]:
        gl.addWidget(label(title,"smallHeading"))
        gl.addWidget(label(sub,"muted",True))
    gl.addSpacing(3)
    gl.addWidget(button("Customize controls  ↗",lambda:w.tabs.setCurrentIndex(2),"quiet"))
    right.addWidget(gestures)
    right.addStretch()
    columns.addLayout(right,4)
    workspace=QWidget()
    workspace.setLayout(columns)
    workspace.setMinimumHeight(850)
    workspace_scroll=QScrollArea()
    workspace_scroll.setWidgetResizable(True)
    workspace_scroll.setFrameShape(QFrame.NoFrame)
    workspace_scroll.setWidget(workspace)
    base.addWidget(workspace_scroll,1)
    w.progress=QProgressBar()
    w.progress.hide()
    base.addWidget(w.progress)
    session,bar=card("sessionBar")
    bar.setContentsMargins(18,14,18,14)
    top=QHBoxLayout()
    state=QVBoxLayout()
    state.setSpacing(5)
    w.status=label("Stopped · Practice mode","sessionTitle")
    state.addWidget(w.status)
    w.desktop=QCheckBox("Control my Windows desktop")
    w.desktop.toggled.connect(w.toggle_desktop)
    state.addWidget(w.desktop)
    top.addLayout(state,1)
    w.start_button=button("Start   Ctrl Alt S",w.start,"primary")
    top.addWidget(w.start_button)
    top.addWidget(button("Stop   Ctrl Alt X",w.stop,"stop"))
    bar.addLayout(top)
    w.notice=label("Open your camera, calibrate, then practice.","notice",True)
    bar.addWidget(w.notice)
    base.addWidget(session)
    w.tabs.addTab(page,"Overview")


def tutorial(w):
    page=QWidget()
    layout=QVBoxLayout(page)
    layout.setContentsMargins(0,6,0,0)
    welcome,wl=card()
    wl.addWidget(label("LEARN AT YOUR OWN PACE","eyebrow"))
    row=QHBoxLayout()
    row.setSpacing(34)
    row.addWidget(GestureArt(),2)
    text=QVBoxLayout()
    text.setSpacing(18)
    w.lesson_title=label("","lessonTitle",True)
    w.lesson=label("","lessonBody",True)
    text.addStretch()
    text.addWidget(w.lesson_title)
    text.addWidget(w.lesson)
    text.addWidget(label("No camera footage leaves your computer.","muted"))
    text.addStretch()
    row.addLayout(text,3)
    wl.addLayout(row,1)
    bottom=QHBoxLayout()
    bottom.addWidget(button("← Previous",lambda:w.lesson_move(-1)))
    bottom.addStretch()
    w.next_lesson=button("Next →",lambda:w.lesson_move(1),"primary")
    bottom.addWidget(w.next_lesson)
    wl.addLayout(bottom)
    layout.addWidget(welcome,1)
    tip,tl=card("sessionBar")
    tl.addWidget(label("Made to feel natural","sectionTitle"))
    tl.addWidget(label("Start with small movements. Find a comfortable position. You can always come back to practice.","muted",True))
    layout.addWidget(tip)
    w.tabs.addTab(page,"Learn")
    w.show_lesson()


class PreferenceSlider(QWidget):
    def __init__(self, low, high, value, left, right):
        super().__init__()
        self.low, self.high = low, high
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(3)
        self.slider = QSlider(Qt.Horizontal)
        self.slider.setRange(0, 1000)
        self.setValue(value)
        layout.addWidget(self.slider)
        ends = QHBoxLayout()
        ends.addWidget(label(left, "muted"))
        ends.addStretch()
        ends.addWidget(label(right, "muted"))
        layout.addLayout(ends)

    def value(self):
        return float(self.low + self.slider.value()/1000*(self.high-self.low))

    def setValue(self, value):
        self.slider.setValue(round((value-self.low)/(self.high-self.low)*1000))


def preferences(w):
    scroll=QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.NoFrame)
    body=QWidget()
    content=QVBoxLayout(body)
    content.setContentsMargins(0,6,8,0)
    content.setSpacing(16)
    w.controls={}
    panel,pl=card()
    pl.addWidget(label("Choose your camera","sectionTitle"))
    w.camera_help=label("Looking for connected cameras…","muted",True)
    pl.addWidget(w.camera_help)
    camera=QComboBox()
    camera.addItem(w.settings.camera_name or "Default camera", {"index":w.settings.camera,"name":w.settings.camera_name or "Default camera","path":w.settings.camera_path})
    camera.setAccessibleName("Camera")
    w.controls["camera"]=camera
    row=QHBoxLayout()
    row.addWidget(camera,1)
    w.rescan_button=button("Refresh cameras",w.scan_cameras)
    row.addWidget(w.rescan_button)
    pl.addLayout(row)
    mirror=QCheckBox("Mirror the preview like a selfie")
    mirror.setChecked(w.settings.mirror)
    w.controls["mirror"]=mirror
    pl.addWidget(mirror)
    pl.addWidget(label("Which hand controls the cursor?","smallHeading"))
    hand_choice=QComboBox()
    hand_choice.addItem("Left hand", "left")
    hand_choice.addItem("Right hand", "right")
    hand_choice.setCurrentIndex(hand_choice.findData(w.settings.controlling_hand))
    w.controls["controlling_hand"]=hand_choice
    pl.addWidget(hand_choice)
    pl.addWidget(label("Show this hand ALONE first when opening the camera. It becomes the control hand; then the other hand may be visible. Use Reassign hand if you assigned the wrong hand.","muted",True))
    circle=QCheckBox("Start control with the index-circle gesture")
    circle.setChecked(w.settings.gesture_start)
    w.controls["gesture_start"]=circle
    pl.addWidget(circle)
    pl.addWidget(label("Start: raise only your index and draw a circle parallel to your desk in 1–2 seconds. Stop: open your palm, then close your fist within 2 seconds. Camera must be open. Keyboard fallback: Ctrl Alt S / Ctrl Alt X.","muted",True))
    content.addWidget(panel)
    movement,ml=card()
    ml.addWidget(label("How should the cursor feel?","sectionTitle"))
    for name,title,help_text,low,high,left,right in [
        ("sensitivity","Cursor speed","How far the cursor travels when you move your hand.",200,4000,"Slower","Faster"),
        ("smoothing","Steady the cursor","Reduce shaking. A steadier cursor may feel slightly slower to respond.",.001,.2,"Responsive","Steadier"),
        ("acceleration","Boost fast movements","Move your hand quickly to cover more of the screen.",0,3,"No boost","More boost"),
        ("scroll_speed","Scrolling speed","How quickly pages move when you use a scrolling gesture.",5,100,"Slower","Faster")]:
        ml.addWidget(label(title,"smallHeading"))
        ml.addWidget(label(help_text,"muted",True))
        field=PreferenceSlider(low,high,getattr(w.settings,name),left,right)
        field.slider.setAccessibleName(title)
        w.controls[name]=field
        ml.addWidget(field)
    content.addWidget(movement)
    panel,pl=card()
    pl.addWidget(label("Choose how you click","sectionTitle"))
    pl.addWidget(label("Finger taps: bend your index to left-click; bend your middle finger to right-click. Hold a click to drag.","muted",True))
    form=QFormLayout()
    form.setVerticalSpacing(12)
    choices=[("Left click","left"),("Right click","right"),("Scroll a page","scroll"),("Zoom in / out","zoom"),("Do nothing","none")]
    for name,title,items in [("click_mode","Click method",[("Tap fingers like mouse buttons","tap"),("Pinch thumb and index finger","pinch")]),("index_action","Index finger tap",choices),("middle_action","Middle finger tap",choices),("pinch_action","Thumb + index pinch",choices)]:
        field=QComboBox()
        for text,value in items: field.addItem(text,value)
        field.setCurrentIndex(field.findData(getattr(w.settings,name)))
        field.setAccessibleName(title)
        w.controls[name]=field
        form.addRow(title,field)
    pl.addLayout(form)
    pl.addWidget(label("For Scroll or Zoom, hold the assigned gesture and move your hand up or down.","muted",True))
    content.addWidget(panel)
    advanced,al=card()
    al.addWidget(label("Adjust recognition only if gestures are being misread.","muted",True))
    for name,title,help_text,low,high,left,right in [
        ("debounce","Ignore accidental taps","A longer hold helps reject brief, unintended finger movements.",.03,.25,"Quicker clicks","Fewer accidental clicks"),
        ("finger_angle","Recognize straight fingers","How straight a finger must be before it counts as raised.",110,175,"More relaxed","Straighter"),
        ("pinch_threshold","Pinch click distance","How close thumb and index must be to count as a pinch.",.1,.7,"Closer together","Further apart")]:
        al.addWidget(label(title,"smallHeading"))
        al.addWidget(label(help_text,"muted",True))
        field=PreferenceSlider(low,high,getattr(w.settings,name),left,right)
        field.slider.setAccessibleName(title)
        w.controls[name]=field
        al.addWidget(field)
    advanced.hide()
    toggle=button("Advanced gesture tuning",lambda checked:advanced.setVisible(checked),"quiet")
    toggle.setCheckable(True)
    content.addWidget(toggle)
    content.addWidget(advanced)
    content.addWidget(label("Saving stops control. Reopen the camera afterward; recalibrate if you changed cameras.","muted",True))
    content.addWidget(button("Save preferences",w.apply_settings,"primary"))
    content.addStretch()
    scroll.setWidget(body)
    w.tabs.addTab(scroll,"Preferences")


def roadmap(w):
    page=QWidget()
    layout=QVBoxLayout(page)
    layout.setContentsMargins(0,6,0,0)
    title=label("A little more possibility.","lessonTitle")
    layout.addWidget(title)
    layout.addWidget(label("What works now, and what we want to build next.","muted"))
    grid=QGridLayout()
    grid.setSpacing(16)
    for i,(eyebrow,title,body) in enumerate([
        ("AVAILABLE IN THE PROTOTYPE","Your everyday mouse","Move, click, drag and recenter with one hand. Remap built-in gestures, practice and tune your comfortable range."),
        ("NEXT · HARDWARE VALIDATION","Ready for real desks","Windows camera trials, installer testing, lower-spec performance and better setup guidance."),
        ("FUTURE · PERSONALIZATION","Your gestures. Your rules.","Record personal gestures, train recognition locally and map commands or recorded PC actions to a gesture."),
        ("FUTURE · MORE WAYS TO MOVE","Beyond one hand","Two-hand gestures, typing, improved camera-position calibration and multiple displays.")]):
        panel,pl=card()
        pl.addWidget(label(eyebrow,"eyebrow"))
        pl.addWidget(label(title,"sectionTitle"))
        pl.addWidget(label(body,"muted",True))
        pl.addStretch()
        grid.addWidget(panel,i//2,i%2)
    layout.addLayout(grid,1)
    panel,pl=card("sessionBar")
    pl.addWidget(label("Privacy is part of the design.","sectionTitle"))
    pl.addWidget(label("Camera processing stays on your PC. Only preferences are saved. No analytics, no video recordings, and desktop control starts off every time.","muted",True))
    layout.addWidget(panel)
    w.tabs.addTab(page,"Roadmap")


def refresh(w):
    state = w.camera_state
    running = state == "on"
    w.open_button.setText({"off": "Open camera", "opening": "Cancel opening", "on": "Close camera", "closing": "Closing…"}[state])
    w.open_button.setEnabled(state != "closing")
    w.camera_badge.setText({"off": "CAMERA OFF", "opening": "OPENING", "on": "CAMERA ON", "closing": "CLOSING"}[state])
    w.practice_badge.setText("DESKTOP CONTROL ON" if w.output else "NO DESKTOP INPUT")
    if w.calibration is not None:
        status = "Calibrating hand range"
    elif not running:
        status = {"off": "Camera is off", "opening": "Opening camera", "closing": "Closing camera"}[state]
    elif w.engine.enabled:
        status = w.engine.status
    elif w.sample is not None:
        status = "Hand detected — press Start"
    elif w.engine.status.startswith("Hand lost"):
        status = "Hand lost — show your hand, then press Start"
    else:
        status = "Show one hand to begin"
    w.status.setText(status + (" · Desktop control" if w.output else " · Practice mode"))
    s = w.sample
    if not running:
        hint = "Open camera to begin." if state == "off" else "Waiting for camera…"
    elif s is None:
        hint = w.selection_hint or "Show only your control hand first."
    elif s.palm:
        hint = "Open palm detected — close your fist within 2 seconds to stop, or resume mouse pose." if w.engine.enabled else "Open palm recognized. To start: raise only your index, curl the other fingers, then trace a circle."
    elif s.pointing and not w.engine.enabled:
        hint = w.engine.circle.hint if w.settings.gesture_start else "Gesture start is off. Enable it in Preferences or press Start."
    elif s.mouse and s.index and s.middle:
        hint = "Mouse pose detected — move your hand." if w.engine.enabled else "Mouse pose detected — press Start to practice."
    elif w.settings.click_mode == "pinch" and s.mouse:
        hint = "Pinch mode: release thumb + index to arm, then pinch to click."
    elif not w.engine.enabled and w.settings.gesture_start:
        raised = ", ".join(name for name in ("index","middle","ring","little") if getattr(s,name)) or "none"
        hint = "For gesture start, raise only index. Fingers currently recognized as raised: " + raised
    else:
        hint = "Hand detected. Extend index + middle; curl ring + little fingers for mouse control."
    if s is not None:
        hint = (w.selection_hint or "Control hand detected")+" · "+hint
    w.pose_hint.setText(hint)
    w.setup_labels[0].setText("Camera connected" if running else "Connect your camera")
    w.setup_labels[1].setText("Range calibrated" if w.settings.calibrated else "Find your range")
    w.setup_labels[2].setText("Walkthrough complete" if w.settings.tutorial_complete else "Learn the gestures")


STYLE = """
QWidget { color: #e9eeed; font-family: 'Segoe UI', 'DejaVu Sans'; font-size: 13px; }
QMainWindow, QStackedWidget, QScrollArea, QScrollArea > QWidget > QWidget { background: #101317; }
QWidget { background: transparent; }
QMainWindow { background: #101317; }
QFrame#sidebar { background: #171b20; border-right: 1px solid #292e34; }
QFrame#card { background: #191e24; border: 1px solid #2b3239; border-radius: 14px; }
QFrame#sessionBar { background: #1b2526; border: 1px solid #344740; border-radius: 12px; }
QFrame#railNote { background: #20282a; border: 1px solid #303b3b; border-radius: 10px; }
QLabel { border: none; background: transparent; }
QLabel#brand { font-size: 21px; font-weight: 700; letter-spacing: -0.6px; }
QLabel#pageTitle { font-size: 30px; font-weight: 700; letter-spacing: -0.8px; }
QLabel#lessonTitle { font-size: 27px; font-weight: 650; }
QLabel#lessonBody { font-size: 16px; color: #c5cfca; }
QLabel#sectionTitle { font-size: 17px; font-weight: 600; }
QLabel#smallHeading { font-size: 13px; font-weight: 600; }
QLabel#sessionTitle { font-size: 15px; font-weight: 600; color: #a9f0ce; }
QLabel#muted { color: #a2afaf; font-size: 12px; }
QLabel#subtle { color: #879393; font-size: 10px; }
QLabel#eyebrow { color: #9baea7; font-size: 9px; font-weight: 600; letter-spacing: 1.3px; }
QLabel#badge { background: #20362d; color: #a3ecc9; border: 1px solid #355445; border-radius: 12px; padding: 8px; font-size: 10px; font-weight: 600; }
QLabel#stepNumber { background: #253732; border: 1px solid #3b554a; border-radius: 10px; color: #a4e7c8; font-size: 12px; }
QLabel#notice { color: #abbfb4; font-size: 11px; }
QPushButton { background: #283038; border: 1px solid #3b464e; border-radius: 8px; padding: 10px 15px; font-weight: 600; font-size: 12px; }
QPushButton:hover { background: #34413f; border-color: #73998b; }
QPushButton:focus { border: 2px solid #a3ecc9; }
QPushButton:pressed { background: #466356; }
QPushButton#primary { background: #a1edc8; color: #10271b; border: 1px solid #a1edc8; }
QPushButton#primary:hover { background: #bff8df; }
QPushButton#stop { background: #302a2b; border-color: #715454; color: #f0bab6; }
QPushButton#quiet { background: transparent; border: 1px solid #354148; color: #bbcbc5; }
QPushButton#nav { text-align: left; background: transparent; border: 1px solid transparent; padding: 12px 10px; color: #aab5b7; font-size: 12px; }
QPushButton#nav:hover { background: #222d2c; }
QPushButton#nav:checked { background: #293d34; border-color: #355347; color: #b6f2d5; }
QSlider::groove:horizontal { height: 6px; background: #35443c; border-radius: 3px; }
QSlider::sub-page:horizontal { background: #86cfa9; border-radius: 3px; }
QSlider::handle:horizontal { background: #b7f1cf; width: 18px; margin: -6px 0; border-radius: 9px; }
QSpinBox, QDoubleSpinBox, QComboBox { background: #11181b; border: 1px solid #3c4a4b; padding: 9px; border-radius: 6px; min-height: 18px; }
QComboBox QAbstractItemView { background: #1c2829; color: #e9eeed; selection-background-color: #3c6250; }
QCheckBox { spacing: 10px; padding: 3px 0; color: #c2cec7; font-size: 12px; }
QCheckBox::indicator { width: 16px; height: 16px; border: 1px solid #70867b; border-radius: 4px; background: #141e19; }
QCheckBox::indicator:checked { background: #9ae9c2; border: 3px solid #385b48; }
QProgressBar { background: #203129; border: none; border-radius: 5px; color: #d4f4e4; text-align: center; }
QProgressBar::chunk { background: #579778; border-radius: 5px; }
QScrollBar:vertical { background: #151d1d; width: 9px; border-radius: 4px; }
QScrollBar::handle:vertical { background: #485b53; min-height: 30px; border-radius: 4px; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QToolTip { color: #eef8f2; background: #273e32; border: 1px solid #6c9880; padding: 8px; }
"""
