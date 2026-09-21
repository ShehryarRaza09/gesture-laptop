"""One Euro Filter wrapper + fallback exponential smoother."""
try:
    from one_euro_filter import OneEuroFilter
    HAS_OEF = True
except Exception:
    HAS_OEF = False

import config


class CursorFilter:
    """Smooths cursor motion. Uses One Euro Filter if available."""

    def __init__(self):
        self.has_oef = HAS_OEF
        if self.has_oef:
            self.fx = OneEuroFilter(
                freq=config.OEF_FREQ,
                mincutoff=config.OEF_MINCUTOFF,
                beta=config.OEF_BETA,
            )
            self.fy = OneEuroFilter(
                freq=config.OEF_FREQ,
                mincutoff=config.OEF_MINCUTOFF,
                beta=config.OEF_BETA,
            )
        else:
            self.px, self.py = None, None

    def apply(self, x, y):
        if self.has_oef:
            return self.fx(x), self.fy(y)
        # Fallback: exponential smoothing
        if self.px is None:
            self.px, self.py = x, y
        s = config.SMOOTHENING
        self.px += (x - self.px) / s
        self.py += (y - self.py) / s
        return self.px, self.py
