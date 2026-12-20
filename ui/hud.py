"""Heads-up display for the play scene (glass plates, key-caps, clean spacing)."""
import math, pygame
from game import assets as A
from game.economy import xp_needed, capacity, RODS, BAITS
from game.fishing import IDLE, WAITING, BITE, REEL, RESULT
from game.fish import FISH
from game.settings import RARITY_COLORS
from game.locations import LOC
from .widgets import (panel, bar, glass, keycap, rich_line, rich_width, rarity_tag, dim, _blend_rect, _vgrad,
                      WOOD, WOOD_D, PARCH, INK, FRAME, GOLD, toast_list_draw, Button)

HINTS = [("I", "Bag"), ("S", "Shop"), ("C", "Book"), ("M", "Map"), ("Q", "Quests"), ("A", "Tank"),
         ("K", "Craft"), ("T", "Tourney"), ("F12", "Photo"), ("ESC", "Menu")]
DROP_ORDER = ["F12", "K", "T", "A", "C"]          # removed first if the bar gets too tight
WEATHER_COL = {"Sunny": (255, 226, 130), "Cloudy": (200, 214, 232), "Rainy": (150, 200, 255), "Foggy": (214, 220, 226)}

class HUD:
    def __init__(self, game): self.g = game; self.toasts = []; self.ok_btn = Button((540, 520, 200, 50), "OK", self.dismiss); self.t = 0.0
    def toast(self, text, color=(255, 200, 80), life=3.2): self.toasts.append({"text": text, "color": color, "life": life, "max": life})
    def dismiss(self):
        if self.g.play.fishing.state == RESULT: self.g.play.fishing.state = IDLE
    def update(self, dt):
        self.t += dt
        for t in self.toasts: t["life"] -= dt
        self.toasts = [t for t in self.toasts if t["life"] > 0]

    # ------------------------------------------------------------------ main
    def draw(self, surf):
        g = self.g; sv = g.save; fs = g.play.fishing; w = g.play.world
        self.draw_stats(surf, sv); self.draw_place(surf, sv, w); self.draw_bottom(surf, sv)
        if sv.get("tourney"): self.draw_tourney(surf, sv["tourney"])
        self.draw_state(surf, fs); self.draw_reel(surf, fs); self.draw_result(surf, fs)
        toast_list_draw(surf, self.toasts)

    def draw_stats(self, surf, sv):
        r = pygame.Rect(12, 10, 322, 98); glass(surf, r)
        surf.blit(A.scaled("icon_coin", h=36), (24, 16)); A.text(surf, "%d" % sv["coins"], 30, (68, 13), color=GOLD)
        n, cap = len(sv["fish_inv"]), capacity(sv); full = n >= cap
        txt = "%d/%d" % (n, cap); col = (255, 128, 108) if full else (236, 222, 196)
        tw = A.font(20).size(txt)[0]; A.text(surf, txt, 20, (r.right - 16, 33), anchor="midright", color=col)
        ic = A.scaled("icon_bucket", h=28); surf.blit(ic, ic.get_rect(midright=(r.right - 22 - tw, 33)))
        # level badge + xp bar
        c = (38, 76); pygame.draw.circle(surf, FRAME, c, 19); pygame.draw.circle(surf, (255, 200, 70), c, 16)
        pygame.draw.circle(surf, (255, 236, 150), (c[0] - 4, c[1] - 5), 5)
        A.text(surf, str(sv["level"]), 20, c, anchor="center", color=INK, shadow=False)
        need = xp_needed(sv["level"]); bar(surf, (64, 66, 246, 20), sv["xp"] / need, (90, 170, 255), label="%d / %d XP" % (sv["xp"], need))

    def draw_place(self, surf, sv, w):
        r = pygame.Rect(946, 10, 322, 98); glass(surf, r)
        A.text(surf, LOC[sv["location"]].name, 26, (r.centerx, 12), anchor="midtop")
        pygame.draw.line(surf, (255, 220, 150, 90), (r.left + 28, 49), (r.right - 28, 49), 1)
        A.text(surf, "%s   %s" % (w.clock, w.period), 22, (r.centerx, 53), anchor="midtop", color=(255, 244, 214))
        A.text(surf, w.weather, 18, (r.centerx, 77), anchor="midtop", color=WEATHER_COL.get(w.weather, (190, 225, 255)))

    def draw_bottom(self, surf, sv):
        rod = RODS[sv["rod"]][0]; b = BAITS.get(sv["bait"])
        bt = "%s x%d" % (b[0], sv["baits"].get(sv["bait"], 0)) if b else "No bait"
        fr, fb = A.font(19), A.font(19)
        w = 14 + 34 + fr.size(rod)[0] + 22 + 30 + fb.size(bt)[0] + 16; r = pygame.Rect(12, 674, w, 40); glass(surf, r, radius=12)
        surf.blit(A.scaled("icon_rod", h=30), (r.left + 12, r.centery - 15)); x = r.left + 14 + 34
        t = A.text(surf, rod, 19, (x, r.centery), anchor="midleft"); x = t.right + 12
        pygame.draw.line(surf, (255, 220, 150), (x, r.top + 10), (x, r.bottom - 10), 1); x += 12
        surf.blit(A.scaled("icon_worm", h=28), (x, r.centery - 14)); A.text(surf, bt, 19, (x + 32, r.centery), anchor="midleft", color=(255, 226, 150) if b else (190, 170, 150))
        # key hints
        avail = 1268 - (r.right + 12); items = list(HINTS)
        def width(its): return 24 + sum(max(26, A.font(15).size(k)[0] + 14) + 6 + A.font(15, False).size(l)[0] + 16 for k, l in its)
        for k in DROP_ORDER:
            if width(items) <= avail: break
            items = [i for i in items if i[0] != k]
        hw = width(items); hr = pygame.Rect(0, 674, hw, 40); hr.right = 1268; glass(surf, hr, radius=12, alpha=170)
        x = hr.left + 14
        for k, l in items:
            kr = keycap(surf, k, (x, hr.centery - 1), 15); x = kr.right + 6
            t = A.text(surf, l, 15, (x, hr.centery), anchor="midleft", color=(240, 228, 204), bold=False); x = t.right + 16

    def draw_tourney(self, surf, tr):
        from game.extras import standings
        r = pygame.Rect(946, 118, 322, 150); glass(surf, r)
        A.text(surf, "Tournament", 20, (r.left + 18, r.top + 10), color=GOLD)
        A.text(surf, "%d:%02d" % (tr["t"] // 60, tr["t"] % 60), 22, (r.right - 18, r.top + 10), anchor="topright", color=(255, 244, 214))
        pygame.draw.line(surf, (255, 220, 150, 90), (r.left + 16, r.top + 40), (r.right - 16, r.top + 40), 1)
        for i, (n, sc, me) in enumerate(standings(tr)):
            col = GOLD if me else (255, 248, 225); y = r.top + 50 + i * 24
            if me: _blend_rect(surf, (255, 214, 90, 40), (r.left + 8, y - 2, r.w - 16, 24), 8)
            A.text(surf, "%d.  %s" % (i + 1, n), 18, (r.left + 18, y), color=col); A.text(surf, str(sc), 18, (r.right - 18, y), anchor="topright", color=col)

    # --------------------------------------------------------------- states
    def draw_state(self, surf, fs):
        msg = {IDLE: "Press SPACE to cast", WAITING: "Waiting for a bite...", BITE: "BITE!  Press SPACE!"}.get(fs.state)
        if fs.state == IDLE and fs.msg: msg = fs.msg + "   (SPACE to cast again)"
        if not msg: return
        bite = fs.state == BITE; size = 34 if bite else 24; wd = rich_width(msg, size) + 56
        r = pygame.Rect(0, 0, min(wd, 600), 54 if bite else 46); r.center = (640, 38)
        if bite:
            k = 1 + 0.04 * math.sin(self.t * 14); r = r.inflate(int(r.w * (k - 1)), int(r.h * (k - 1)))
            glass(surf, r, alpha=225, radius=24, tint=(110, 24, 20), border=(255, 130, 100))
        else: glass(surf, r, alpha=175, radius=22)
        rich_line(surf, msg, size, r.center, (255, 236, 200) if bite else (255, 248, 225))

    def draw_reel(self, surf, fs):
        if fs.state != REEL: return
        x0, y0 = 340, 215
        panel(surf, (x0 - 30, y0 - 56, 660, 120))
        A.text(surf, "Hold SPACE to move the green zone onto the fish!", 20, (640, y0 - 36), anchor="center", color=INK, shadow=False, bold=False)
        track = pygame.Rect(x0, y0 - 8, fs.bar_w, 34)
        pygame.draw.rect(surf, FRAME, track.inflate(8, 8), border_radius=12)
        surf.blit(_vgrad(track.size, (60, 122, 176), (30, 78, 128), 9), track.topleft)
        z = pygame.Rect(x0 + int(fs.zone), y0 - 8, fs.zone_w, 34)
        surf.blit(_vgrad(z.size, (140, 236, 120), (70, 176, 70), 9), z.topleft); pygame.draw.rect(surf, (214, 255, 200), z, 2, border_radius=9)
        fi = A.fish_img(fs.fish, h=26); surf.blit(fi, fi.get_rect(center=(x0 + int(fs.fpos), y0 + 9)))
        bar(surf, (x0, y0 + 36, fs.bar_w, 16), fs.progress, (255, 190, 60) if fs.progress < 0.8 else (110, 220, 90))
        A.text(surf, "Reel", 15, (x0 - 10, y0 + 44), anchor="midright", color=INK, shadow=False)

    def draw_result(self, surf, fs):
        if fs.state != RESULT: return
        dim(surf)
        r = pygame.Rect(0, 0, 560, 392); r.center = (640, 358); panel(surf, r, "Great catch!" if fs.caught else "Oh no!")
        f = fs.fish
        if fs.caught:
            col = RARITY_COLORS[f.rarity]
            glow = pygame.Surface((220, 220), pygame.SRCALPHA)
            for rr in range(100, 0, -4): pygame.draw.circle(glow, col + (int(8 + (100 - rr) * 0.9),), (110, 110), rr)
            surf.blit(glow, glow.get_rect(center=(640, r.top + 132)))
            if fs.perfect: surf.blit(A.scaled("perfect", w=190), (640 - 95, r.top + 34))
            fi = A.fish_img(f, h=90); surf.blit(fi, fi.get_rect(center=(640, r.top + 142)))
            if getattr(fs, "fish_new", False): rarity_tag(surf, "NEW SPECIES!", (255, 110, 100), (r.right - 36, r.top + 44), 18, "topright")
            A.text(surf, f.name, 32, (640, r.top + 198), anchor="midtop", color=INK, shadow=False)
            rarity_tag(surf, f.rarity, col, (640, r.top + 242), 18)
            A.text(surf, "%.2f kg   -   worth %d coins" % (fs.weight, fs.value), 22, (640, r.top + 284), anchor="midtop", color=INK, shadow=False, bold=False)
        else:
            sf = A.fish_img(f, h=70); surf.blit(sf, sf.get_rect(center=(640, r.top + 140)))
            A.text(surf, fs.msg, 26, (640, r.top + 235), anchor="center", color=INK, shadow=False)
        self.ok_btn.rect.midbottom = (640, r.bottom - 22); self.ok_btn.draw(surf)
