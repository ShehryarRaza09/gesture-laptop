"""Finger detection + gesture classification. Verified against debug log."""
import config
from utils import distance

THUMB_TIP = 4
THUMB_IP = 3
INDEX_TIP = 8
INDEX_PIP = 6
MIDDLE_TIP = 12
MIDDLE_PIP = 10
RING_TIP = 16
RING_PIP = 14
PINKY_TIP = 20
PINKY_PIP = 18


def fingers_up(lm_list, hand_label):
    """Return [thumb, index, middle, ring, pinky] as 1/0."""
    fingers = []

    if hand_label == "Right":
        fingers.append(1 if lm_list[THUMB_TIP][0] > lm_list[THUMB_IP][0] else 0)
    else:
        fingers.append(1 if lm_list[THUMB_TIP][0] < lm_list[THUMB_IP][0] else 0)

    for tip, pip in [(INDEX_TIP, INDEX_PIP),
                     (MIDDLE_TIP, MIDDLE_PIP),
                     (RING_TIP, RING_PIP),
                     (PINKY_TIP, PINKY_PIP)]:
        fingers.append(1 if lm_list[tip][1] < lm_list[pip][1] else 0)
    return fingers


def classify(lm_list, hand_label):
    """Return a simple gesture label."""
    f = fingers_up(lm_list, hand_label)
    thumb, index, middle, ring, pinky = f

    pinch = distance(lm_list[INDEX_TIP], lm_list[THUMB_TIP])
    is_pinch = pinch < config.PINCH_DISTANCE

    # ---- Compute INDEPENDENT signals (ignore the buggy 'index' flag) ----
    # MediaPipe reports index=0 during OK, but middle/ring/pinky correctly.
    # So we detect OK by: pinch touching + those 3 fingers clearly up.
    three_fingers_up = (middle == 1 and ring == 1 and pinky == 1)

    # ---- STRICT OK: thumb+index touching AND middle+ring+pinky UP ----
    if is_pinch and three_fingers_up:
        return "OK_CLICK"

    # ---- PINCH (drag): thumb+index touching AND all other fingers DOWN ----
    if is_pinch and middle == 0 and ring == 0 and pinky == 0:
        return "PINCH"

    # ---- PINKY ONLY -> right click ----
    if pinky and not thumb and not index and not middle and not ring:
        return "PINKY"

    # ---- Two fingers -> SCROLL ----
    if index and middle and not ring and not pinky:
        return "SCROLL"

    # ---- Index only -> MOVE ----
    if index and not middle and not ring and not pinky:
        return "MOVE"

    # ---- Fist ----
    if thumb == 0 and index == 0 and middle == 0 and ring == 0 and pinky == 0:
        return "FIST"

    # ---- Open palm ----
    if thumb and index and middle and ring and pinky:
        return "PALM"

    # ---- Thumb only -> volume ----
    if thumb and not index and not middle and not ring and not pinky:
        return "THUMB"

    return "NONE"


class GestureStabilizer:
    def __init__(self, n):
        self.n = n
        self.last = None
        self.count = 0
        self.fired = False

    def update(self, gesture):
        if gesture == self.last:
            self.count += 1
        else:
            self.last = gesture
            self.count = 1
            self.fired = False

        if self.count >= self.n and not self.fired:
            self.fired = True
            return True
        return False

    def reset(self):
        self.last = None
        self.count = 0
        self.fired = False
