"""The main fishing scene: world rendering, input, and fishing flow."""
import math, random, pygame
from . import assets as A
from .fishing import Fishing, IDLE, CASTING, WAITING, BITE, REEL, RESULT
from .player import Player
from .weather import World
from .locations import LOC
from .economy import BOATS

WATER_Y = 390

def make_band(name, w=1280, h=720, y0=40):
    """Crop the sheet background to a 16:9 band and upscale smoothly."""
    src = A.img(name); sw, sh = src.get_size(); ch = int(sw * h / w)
    y0 = min(y0, sh - ch); band = src.subsurface((0, y0, sw, ch)).copy()
    return pygame.transform.smoothscale(band, (w, h)).convert()

class PlayScene:
    def __init__(self, game):
        self.g = game; sv = game.save
        self.world = World(sv["time_of_day"], sv["weather"])
        self.audio = game.audio; self.fishing = Fishing(sv, self.world, game.audio)
        self.player = Player(); self.t = 0.0; self.bg = {}
        for n, y in (("bg_day", 40), ("bg_sunset", 22), ("bg_night", 40)): self.bg[n] = make_band(n, y0=y)
        rnd = random.Random(3); self.shimmer = pygame.Surface((1280, 340), pygame.SRCALPHA)
        for _ in range(170):
            x, y, w = rnd.randint(0, 1280), rnd.randint(0, 335), rnd.randint(14, 60)
            pygame.draw.line(self.shimmer, (255, 255, 255, rnd.randint(40, 110)), (x, y), (x + w, y), 2)
        self.rain = [[random.randint(0, 1280), random.randint(0, 720), random.uniform(0.7, 1.2)] for _ in range(140)]
        self.fog = pygame.Surface((1280, 720), pygame.SRCALPHA)
        for i in range(0, 720, 4):
            a = int(120 * max(0, 1 - abs(i - 420) / 260)); pygame.draw.rect(self.fog, (235, 240, 245, a), (0, i, 1280, 4))
        self.fx = []   # splash effects
        self.bob_pos = (0, 0); self.line_prog = 0.0; self.shown_result = False
        self.dim = pygame.Surface((1280, 720), pygame.SRCALPHA); self.tintcache = {}
        self.last_state = IDLE
        self.glow = pygame.Surface((240, 240), pygame.SRCALPHA)
        for r in range(115, 0, -5): pygame.draw.circle(self.glow, (255, 190, 80, int(4 + (115 - r) * 0.45)), (120, 120), r)
        self.ocean_bg = self.make_ocean()

    def make_ocean(self):
        s = pygame.Surface((1280, 720))
        for y in range(720):
            if y < 340: u = y / 340; c = (int(110 + 120 * u), int(180 + 60 * u), int(240 + 10 * u))
            else: u = (y - 340) / 380; c = (int(40 - 25 * u), int(130 - 80 * u), int(200 - 90 * u))
            pygame.draw.line(s, c, (0, y), (1280, y))
        for cx, cy, r in ((200, 90, 60), (520, 140, 80), (900, 70, 70), (1120, 150, 55)):   # clouds
            for dx, dy, rr in ((0, 0, r), (r * .8, 8, r * .7), (-r * .8, 10, r * .6)):
                cs = pygame.Surface((int(rr * 4), int(rr * 2)), pygame.SRCALPHA); pygame.draw.ellipse(cs, (255, 255, 255, 150), cs.get_rect()); s.blit(cs, (cx + dx - rr * 2, cy + dy - rr))
        pygame.draw.circle(s, (255, 245, 200), (980, 150), 46)
        return s

    # ---------- input
    def event(self, e):
        if e.type == pygame.KEYDOWN:
            if e.key == pygame.K_SPACE: self.fishing.press(); self.after_press()
            elif e.key == pygame.K_i: self.g.open("inventory")
            elif e.key == pygame.K_s: self.g.open("shop")
            elif e.key == pygame.K_c: self.g.open("collection")
            elif e.key == pygame.K_m: self.g.open("map")
            elif e.key == pygame.K_q: self.g.open("quests")
            elif e.key == pygame.K_a: self.g.open("aquarium")
            elif e.key == pygame.K_k: self.g.open("craft")
            elif e.key == pygame.K_t: self.g.open("tourney")
            elif e.key == pygame.K_b: self.cycle_bait()
            elif e.key == pygame.K_ESCAPE: self.g.open("pause")
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.fishing.state == RESULT:
            if self.g.hud.ok_btn.rect.collidepoint(e.pos): self.g.hud.dismiss()
        self.g.hud.ok_btn.event(e, self.audio) if self.fishing.state == RESULT else None

    def cycle_bait(self):
        sv = self.g.save; opts = ["none"] + [b for b, n in sv["baits"].items() if n > 0]
        i = opts.index(sv["bait"]) if sv["bait"] in opts else 0; sv["bait"] = opts[(i + 1) % len(opts)]
        self.audio.play("click")

    def after_press(self):
        fs = self.fishing
        if fs.state == CASTING:
            sv = self.g.save
            rng = 330 + 140 * (self.g.save["boat"] > 0) + 60 * (self.g.save["boat"] > 1)
            self.target = (self.player.FEET[0] + random.randint(300, 520), random.randint(WATER_Y + 150, WATER_Y + 270))
            self.line_prog = 0.0

    # ---------- update
    def update(self, dt):
        self.t += dt; self.world.update(dt); self.player.update(dt)
        keys = pygame.key.get_pressed(); fs = self.fishing
        prev = fs.state; fs.update(dt, keys[pygame.K_SPACE] or pygame.mouse.get_pressed()[0])
        if fs.state == CASTING: self.line_prog = min(1.0, self.line_prog + dt / 0.6)
        if prev != fs.state:
            if fs.state == WAITING: self.add_splash(self.target)
            if fs.state == RESULT: self.on_result()
            if fs.state == BITE: self.add_splash(self.target, small=True)
        if fs.state == BITE and random.random() < 0.15: self.add_splash(self.target, small=True)
        for f in self.fx: f[2] += dt
        self.fx = [f for f in self.fx if f[2] < 0.7]
        sv = self.g.save; sv["time_of_day"] = self.world.t; sv["weather"] = self.world.weather
        sv["play_time"] += dt
        from . import extras
        extras.aq_update(sv, dt); tr = sv.get("tourney")
        if tr:
            tr["t"] -= dt
            if tr["t"] <= 0 and self.fishing.state != RESULT:
                from ui.extras_ui import TourneyUI
                TourneyUI.result = extras.tourney_finish(sv); self.fishing.state = IDLE; self.g.open("tourney"); self.g.audio.play("levelup"); self.g.check_achievements(); self.g.autosave()
        pq = sv.pop("pending_quest", None)
        for t, r in pq or []: self.g.hud.toast("Quest done: %s  +%d" % (t, r), (150, 230, 150))

    def add_splash(self, pos, small=False): self.fx.append([pos[0], pos[1], 0.0, small])

    def on_result(self):
        fs = self.fishing; hud = self.g.hud
        if fs.caught:
            if getattr(fs, "levelups", 0): self.audio.play("levelup"); hud.toast("Level up! You are level %d" % self.g.save["level"], (120, 200, 255))
            tr = self.g.save.get("tourney")
            if tr: tr["score"] += fs.value; hud.toast("Tournament +%d pts" % fs.value, (255, 230, 120), 1.6)
            st = self.g.save["streak"]
            if st >= 3: hud.toast("Streak x%d!  +%d bonus XP" % (st, getattr(fs, "bonus_xp", 0)), (255, 150, 90), 2.5)
            if getattr(fs, "treasure", ""): hud.toast(fs.treasure, (255, 220, 80)); self.audio.play("coin")
            for t, r in getattr(fs, "quest_done", []): hud.toast("Quest done: %s  +%d" % (t, r), (150, 230, 150)); self.audio.play("levelup")
            for n, r in getattr(fs, "new_ach", []): hud.toast("Achievement: %s  +%d coins" % (n, r), (255, 200, 80)); self.audio.play("coin")
            self.g.autosave()

    # ---------- draw
    def draw_bg(self, surf, loc):
        w = self.world; dk = w.darkness()
        if loc.id == "moon": surf.blit(self.bg["bg_night"], (0, 0))
        elif loc.id == "ocean":
            surf.blit(self.ocean_bg, (0, 0)); warm = w.warmth()
            if warm > 0.02: self.dim.fill((255, 140, 70, int(80 * warm))); surf.blit(self.dim, (0, 0))
        else:
            surf.blit(self.bg["bg_day"], (0, 0))
            warm = w.warmth()
            if warm > 0.02: self.blend(surf, "bg_sunset", warm * 0.75)
            if dk > 0.05: self.blend(surf, "bg_night", min(1.0, dk / 0.6))
        if loc.tint[3]:
            key = loc.id
            if key not in self.tintcache:
                s = pygame.Surface((1280, 720), pygame.SRCALPHA); s.fill(loc.tint); self.tintcache[key] = s
            surf.blit(self.tintcache[key], (0, 0))

    def blend(self, surf, name, a):
        s = self.bg[name]; s.set_alpha(int(255 * a)); surf.blit(s, (0, 0)); s.set_alpha(None)

    def draw_water_fx(self, surf, anim):
        if not anim: surf.blit(self.shimmer, (0, WATER_Y), (0, 0, 1280, 330)); return
        o1 = int(self.t * 22) % 1280; o2 = int(self.t * 9) % 1280
        for o, dy in ((o1, 0), (-o2, 14)):
            surf.blit(self.shimmer, (o - 1280, WATER_Y + dy)); surf.blit(self.shimmer, (o, WATER_Y + dy))

    def draw_decor(self, surf, loc):
        if loc.id == "ocean": return
        # keep decor to the right side so it doesn't overlap the dock/player
        spots = [(860, 402, 150), (980, 396, 120), (1100, 402, 170), (1210, 398, 110)]
        for (x, y, h), n in zip(spots, loc.decor + loc.decor):
            s = A.scaled(n, h=h if n not in ("reeds", "flowers", "rock") else int(h * 0.55)); surf.blit(s, s.get_rect(midbottom=(x, y + 10)))

    def draw_dock(self, surf):
        wood = A.scaled("tile_wood", w=60, h=60)
        pygame.draw.rect(surf, (70, 45, 30), (60, 520, 18, 150)); pygame.draw.rect(surf, (70, 45, 30), (280, 520, 18, 150)); pygame.draw.rect(surf, (70, 45, 30), (500, 520, 18, 150))
        for x in range(0, 590, 60): surf.blit(wood, (x, 480))
        pygame.draw.rect(surf, (95, 58, 30), (0, 478, 590, 6)); pygame.draw.rect(surf, (60, 35, 20), (0, 538, 590, 4))
        surf.blit(A.scaled("prop_barrel1", h=70), (20, 440)); surf.blit(A.scaled("prop_crate", h=50), (96, 454))
        lan = A.scaled("prop_lantern", h=70); surf.blit(lan, (236, 438))
        return lan

    def draw_bobber_line(self, surf, tip, fs):
        s = fs.state
        if s in (IDLE, RESULT) or s == CASTING and self.line_prog <= 0: return
        tx, ty = self.target
        if s == CASTING:
            p = self.line_prog; bx = tip[0] + (tx - tip[0]) * p; by = tip[1] + (ty - tip[1]) * p - math.sin(p * math.pi) * 160
        else:
            bx, by = tx, ty + math.sin(self.t * 2.5) * 3
            if s == BITE: by += abs(math.sin(self.t * 20)) * 14
            if s == REEL:
                prog = fs.progress; bx = tx + (self.player.FEET[0] + 120 - tx) * prog * 0.8 + math.sin(self.t * 9) * 6
                by = ty + math.sin(self.t * 12) * 5
        pts = []
        for i in range(21):
            u = i / 20; x = tip[0] + (bx - tip[0]) * u
            y = tip[1] + (by - tip[1]) * u + math.sin(u * math.pi) * (40 if s != REEL else 12) * (1 - (0.7 if s == CASTING else 0))
            pts.append((x, y))
        pygame.draw.lines(surf, (250, 250, 240), False, pts, 2)
        if s == CASTING and self.line_prog < 1: surf.blit(A.scaled("bobber", w=34), (bx - 17, by - 17))
        else:
            b = A.scaled("bobber", w=70); surf.blit(b, b.get_rect(center=(int(bx), int(by) + 6)))
        if s == BITE:
            A.text(surf, "!", 70, (int(bx), int(by) - 80), anchor="center", color=(255, 80, 60))
        self.bob_pos = (bx, by)

    def draw_fx(self, surf):
        for x, y, t, small in self.fx:
            a = 1 - t / 0.7; sp = A.scaled("fx_splash2" if not small else "fx_splash", w=int((70 if small else 130) * (0.6 + t)))
            sp = sp.copy(); sp.set_alpha(int(255 * a)); surf.blit(sp, sp.get_rect(center=(x, y - 10)))

    def draw_weather(self, surf, anim):
        wt = self.world.weather
        if wt in ("Cloudy", "Rainy"):
            self.dim.fill((60, 70, 90, 55 if wt == "Cloudy" else 85)); surf.blit(self.dim, (0, 0))
        if wt == "Rainy":
            for d in self.rain:
                if anim: d[1] += 900 * d[2] * (1 / 60); d[0] -= 120 * (1 / 60)
                if d[1] > 720: d[1] = -20; d[0] = random.randint(0, 1400)
                pygame.draw.line(surf, (200, 220, 245), (d[0], d[1]), (d[0] - 5, d[1] + 16), 1)
        if wt == "Foggy":
            off = int(self.t * 6) % 1280 if anim else 0
            surf.blit(self.fog, (-off, 0)); surf.blit(self.fog, (1280 - off, 0))
            self.dim.fill((235, 240, 245, 40)); surf.blit(self.dim, (0, 0))

    def draw(self, surf):
        anim = self.g.save["settings"]["animations"]; loc = LOC[self.g.save["location"]]
        self.draw_bg(surf, loc); self.draw_decor(surf, loc); self.draw_water_fx(surf, anim)
        if self.g.save["boat"] > 0 and loc.id != "ocean":
            surf.blit(A.scaled("prop_boat", w=170), (1080, 500 + int(math.sin(self.t * 1.5) * 4 * anim)))
        if loc.id == "ocean":
            b = A.scaled("prop_boat", w=200); surf.blit(b, (610, 470 + int(math.sin(self.t * 1.5) * 5 * anim)))
        lan = self.draw_dock(surf)
        if self.g.save.get("pet"):
            from . import pets; pets.draw(surf, self.g.save["pet"], (350, 482), self.t)
        pr = self.player.draw(surf, self.fishing, anim)
        self.draw_bobber_line(surf, self.player.rod_tip, self.fishing); self.draw_fx(surf)
        if self.world.darkness() > 0.3 or loc.id == "moon":     # lantern glow
            surf.blit(self.glow, (255 - 120, 455 - 120))
        nd = self.world.darkness()
        if nd > 0.05 and loc.id != "moon":
            self.dim.fill((10, 15, 50, int(70 * nd))); surf.blit(self.dim, (0, 0))
        self.draw_weather(surf, anim)
