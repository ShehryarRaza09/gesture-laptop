"""Small helpers: FPS counter, distance, logging."""
import os
import time
import numpy as np


class FPSCounter:
    def __init__(self, alpha=0.9):
        self.alpha = alpha
        self.fps = 0.0
        self.prev = time.time()

    def update(self):
        now = time.time()
        dt = now - self.prev
        self.prev = now
        if dt > 0:
            inst = 1.0 / dt
            self.fps = self.alpha * self.fps + (1 - self.alpha) * inst
        return self.fps


def distance(p1, p2):
    return float(np.hypot(p1[0] - p2[0], p1[1] - p2[1]))


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def log(msg, path="logs/session.log"):
    line = f"[{time.strftime('%H:%M:%S')}] {msg}\n"
    try:
        os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
        with open(path, "a", encoding="utf-8") as f:
            f.write(line)
    except Exception:
        pass
