"""Minimal pure-Python One Euro Filter. No external deps."""
import math
import time


class LowPassFilter:
    def __init__(self):
        self.y = None
        self.s = None

    def __call__(self, x, alpha):
        if self.s is None:
            self.s = x
        else:
            self.s = alpha * x + (1 - alpha) * self.s
        self.y = self.s
        return self.y


class OneEuroFilter:
    def __init__(self, freq=30.0, mincutoff=1.0, beta=0.007, dcutoff=1.0):
        self.freq = freq
        self.mincutoff = mincutoff
        self.beta = beta
        self.dcutoff = dcutoff
        self.x_filter = LowPassFilter()
        self.dx_filter = LowPassFilter()
        self.last_time = None
        self.last_x = None

    @staticmethod
    def _alpha(cutoff, freq):
        te = 1.0 / freq
        tau = 1.0 / (2 * math.pi * cutoff)
        return 1.0 / (1.0 + tau / te)

    def __call__(self, x):
        now = time.time()
        if self.last_time is None:
            self.last_time = now
            self.last_x = x
            return x
        dt = now - self.last_time
        if dt <= 0:
            dt = 1.0 / self.freq
        self.last_time = now
        freq = 1.0 / dt

        dx = (x - self.last_x) * freq if self.last_x is not None else 0.0
        self.last_x = x
        dx_hat = self.dx_filter(dx, self._alpha(self.dcutoff, freq))

        cutoff = self.mincutoff + self.beta * abs(dx_hat)
        return self.x_filter(x, self._alpha(cutoff, freq))
