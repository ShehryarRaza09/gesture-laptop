"""All PyAutoGUI side-effects live here."""
import time
import subprocess
import platform
import pyautogui
import config
from utils import clamp

pyautogui.FAILSAFE = False
pyautogui.PAUSE = 0

IS_MAC = platform.system() == "Darwin"


class Controller:
    def __init__(self, screen_w, screen_h):
        self.screen_w = screen_w
        self.screen_h = screen_h
        self.last_click = 0.0
        self.last_right = 0.0
        self.last_middle = 0.0
        self.last_scroll = 0.0
        self.last_volume = 0.0
        self.dragging = False
        self.paused = False

        self.last_single_click_time = 0.0
        self.scroll_anchor_y = None
        self.block_click_until = 0.0

        # Fist hold state
        self.hold_active = False

    # ---------- cursor ----------
    def move(self, x, y):
        x = clamp(x, 0, self.screen_w - 1)
        y = clamp(y, 0, self.screen_h - 1)
        pyautogui.moveTo(x, y, _pause=False)

    # ---------- clicks ----------
    def click(self):
        if self.paused:
            return "blocked"
        now = time.time()
        if now < self.block_click_until:
            return "blocked"

        if (now - self.last_single_click_time) < config.DOUBLE_CLICK_WINDOW:
            pyautogui.doubleClick(_pause=False)
            self.last_single_click_time = 0.0
            self.last_click = now
            return "double"

        pyautogui.click(_pause=False)
        self.last_single_click_time = now
        self.last_click = now
        return "single"

    def block_click_for(self, seconds):
        self.block_click_until = max(self.block_click_until, time.time() + seconds)

    # ---------- FIST HOLD (long press) ----------
    def left_press(self):
        """Press and hold left button. Idempotent."""
        if self.paused:
            return False
        if self.hold_active:
            return True
        pyautogui.mouseDown(button="left", _pause=False)
        self.hold_active = True
        return True

    def left_release(self):
        """Release left button if held."""
        if self.hold_active:
            pyautogui.mouseUp(button="left", _pause=False)
            self.hold_active = False
            return True
        return False

    def right_click(self):
        if self.paused:
            return False
        if time.time() - self.last_right < config.RIGHT_CLICK_COOLDOWN:
            return False
        pyautogui.rightClick(_pause=False)
        self.last_right = time.time()
        return True

    def middle_click(self):
        if self.paused:
            return False
        if time.time() - self.last_middle < config.MIDDLE_CLICK_COOLDOWN:
            return False
        pyautogui.middleClick(_pause=False)
        self.last_middle = time.time()
        return True

    # ---------- drag (pinch) ----------
    def drag_start(self):
        if self.paused or self.dragging:
            return False
        pyautogui.mouseDown(_pause=False)
        self.dragging = True
        return True

    def drag_end(self):
        if self.dragging:
            pyautogui.mouseUp(_pause=False)
            self.dragging = False
            return True
        return False

    # ---------- scroll ----------
    def scroll_joystick(self, finger_y, center_y):
        if self.paused:
            return 0
        if self.scroll_anchor_y is None:
            self.scroll_anchor_y = center_y
        delta = finger_y - self.scroll_anchor_y
        if abs(delta) < config.SCROLL_DEADZONE_PX:
            return 0
        direction = -1 if delta > 0 else 1
        magnitude = min(abs(delta) / config.SCROLL_SPEED_DIVISOR,
                        config.SCROLL_MAX_PER_FRAME)
        clicks = max(1, int(magnitude)) * direction
        pyautogui.scroll(clicks, _pause=False)
        return clicks

    def scroll_reset(self):
        self.scroll_anchor_y = None

    # ---------- volume ----------
    def volume_step(self, up=True):
        if self.paused:
            return False
        if time.time() - self.last_volume < config.VOLUME_COOLDOWN:
            return False
        pyautogui.press("volumeup" if up else "volumedown", _pause=False)
        self.last_volume = time.time()
        return True

    # ---------- media ----------
    def play_pause(self):
        pyautogui.press("playpause", _pause=False)

    # ---------- misc ----------
    def alt_tab(self):
        if self.paused:
            return
        pyautogui.hotkey("command" if IS_MAC else "alt", "tab", _pause=False)

    def toggle_pause(self):
        self.paused = not self.paused
        return self.paused

    def launch(self, name):
        apps = {
            "chrome": {"Windows": ["cmd", "/c", "start", "chrome"],
                       "Darwin": ["open", "-a", "Google Chrome"],
                       "Linux": ["google-chrome"]},
            "vscode": {"Windows": ["cmd", "/c", "start", "", "code"],
                       "Darwin": ["open", "-a", "Visual Studio Code"],
                       "Linux": ["code"]},
            "spotify": {"Windows": ["cmd", "/c", "start", "", "spotify"],
                        "Darwin": ["open", "-a", "Spotify"],
                        "Linux": ["spotify"]},
        }
        system = platform.system()
        cmd = apps.get(name, {}).get(system)
        if cmd:
            try:
                subprocess.Popen(cmd)
                return True
            except Exception:
                return False
        return False
