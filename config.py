"""Central configuration for gesture-laptop project."""

# ---------- Camera ----------
CAM_INDEX = 0
FRAME_WIDTH = 640
FRAME_HEIGHT = 480
TARGET_FPS = 60

# ---------- MediaPipe ----------
INFER_SIZE = 256
MAX_HANDS = 2
MIN_DETECTION_CONFIDENCE = 0.6
MIN_TRACKING_CONFIDENCE = 0.6

# ---------- Cursor ----------
FRAME_REDUCTION = 60
SMOOTHENING = 4
OEF_FREQ = 60
OEF_MINCUTOFF = 1.0
OEF_BETA = 0.01

# ---------- Gestures ----------
PINCH_DISTANCE = 45
GESTURE_STABLE_FRAMES = 3
CLICK_COOLDOWN = 0.30
DOUBLE_CLICK_COOLDOWN = 0.9
DOUBLE_CLICK_WINDOW = 0.50
RIGHT_CLICK_COOLDOWN = 0.6
MIDDLE_CLICK_COOLDOWN = 0.6

# ---------- Click stability ----------
CLICK_STABLE_FRAMES = 5

# ---------- SCROLL (joystick mode) ----------
SCROLL_DEADZONE_PX = 15
SCROLL_SPEED_DIVISOR = 8
SCROLL_MAX_PER_FRAME = 15

# ---------- Volume ----------
VOLUME_STABLE_FRAMES = 6
VOLUME_COOLDOWN = 0.20

# ---------- Drag ----------
DRAG_HOLD_FRAMES = 5

# ---------- Hand-loss smoothing ----------
HAND_GRACE_FRAMES = 8

# ---------- Rendering ----------
SHOW_PREVIEW = True
SHOW_FPS = True
DRAW_LANDMARKS = True
PREVIEW_WIDTH  = 800
PREVIEW_HEIGHT = 500
RENDER_WIDTH  = 480
RENDER_HEIGHT = 300

MAC = False
