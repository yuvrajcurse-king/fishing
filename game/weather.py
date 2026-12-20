"""Game clock (day/night) and weather."""
import random
from .settings import TIMES, WEATHERS

DAY_SECONDS = 240.0   # one in-game day in real seconds

class World:
    def __init__(self, t=0.25, weather="Sunny"):
        self.t = t % 1.0; self.weather = weather; self._wtimer = random.uniform(60, 120)
    def update(self, dt):
        self.t = (self.t + dt / DAY_SECONDS) % 1.0
        self._wtimer -= dt
        if self._wtimer <= 0:
            self.weather = random.choices(WEATHERS, [5, 3, 2, 1.5])[0]
            self._wtimer = random.uniform(60, 150)
    @property
    def period(self):
        t = self.t
        if 0.22 <= t < 0.5: return "Morning"
        if 0.5 <= t < 0.72: return "Afternoon"
        if 0.72 <= t < 0.85: return "Evening"
        return "Night"
    @property
    def clock(self):
        m = int(self.t * 1440); return "%02d:%02d" % (m // 60, m % 60)
    def darkness(self):
        t = self.t
        if 0.25 <= t < 0.72: return 0.0
        if 0.72 <= t < 0.85: return (t - 0.72) / 0.13 * 0.5
        if t >= 0.85: return 0.5 + min(0.2, (t - 0.85) / 0.15 * 0.2)
        if t < 0.25: return 0.7 - (t / 0.25) * 0.7 if t > 0.1 else 0.7
        return 0.0
    def warmth(self):  # sunrise/sunset orange overlay strength
        t = self.t
        for c in (0.25, 0.75):
            d = abs(t - c)
            if d < 0.1: return 1 - d / 0.1
        return 0.0
    def bite_mult(self):
        return {"Sunny":1.0,"Cloudy":1.15,"Rainy":1.35,"Foggy":1.1}[self.weather]
