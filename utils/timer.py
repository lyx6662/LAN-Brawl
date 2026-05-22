"""Frame-based timer and cooldown manager."""


class FrameTimer:
    """Countdown timer that decrements each frame."""

    def __init__(self, duration_frames=0):
        self.duration = duration_frames
        self.remaining = duration_frames

    def tick(self):
        if self.remaining > 0:
            self.remaining -= 1
            return self.remaining == 0
        return True

    def reset(self, duration=None):
        if duration is not None:
            self.duration = duration
        self.remaining = self.duration

    @property
    def is_active(self):
        return self.remaining > 0

    @property
    def progress(self):
        if self.duration == 0:
            return 1.0
        return 1.0 - (self.remaining / self.duration)


class CooldownManager:
    """Manages multiple named cooldowns."""

    def __init__(self):
        self._cooldowns = {}

    def set(self, name, frames):
        self._cooldowns[name] = frames

    def is_ready(self, name):
        return name not in self._cooldowns or self._cooldowns[name] <= 0

    def tick_all(self):
        expired = []
        for name in self._cooldowns:
            self._cooldowns[name] -= 1
            if self._cooldowns[name] <= 0:
                expired.append(name)
        for name in expired:
            del self._cooldowns[name]
