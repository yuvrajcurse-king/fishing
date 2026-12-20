"""Player pose selection and drawing."""
import math, pygame
from . import assets as A
from .fishing import IDLE, CASTING, WAITING, BITE, REEL, RESULT

class Player:
    FEET = (460, 482)
    def __init__(self): self.t = 0.0; self.rod_tip = (520, 330)
    def pose(self, fishing):
        s = fishing.state
        if s == CASTING: return "p_cast"
        if s in (WAITING, BITE): return "p_reel" if s == BITE else "p_cast"
        if s == REEL: return "p_reel"
        if s == RESULT: return "p_celebrate" if fishing.caught else "p_idle"
        return "p_idle"
    def update(self, dt): self.t += dt
    def draw(self, surf, fishing, anim=True):
        name = self.pose(fishing); h = 190 if name in ("p_idle",) else 215
        spr = A.scaled(name, h=h); bob = int(math.sin(self.t * 3) * 2) if anim and name == "p_idle" else 0
        if fishing.state == BITE and anim: bob = int(math.sin(self.t * 40) * 3)
        r = spr.get_rect(midbottom=(self.FEET[0], self.FEET[1] + bob)); surf.blit(spr, r)
        # approximate rod tip: upper right of sprite
        if name in ("p_cast", "p_reel"): self.rod_tip = (r.right - int(r.width * 0.12), r.top + int(r.height * 0.08))
        else: self.rod_tip = (r.right - 20, r.top + 70)
        return r
