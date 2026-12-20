import math, pygame
from game import assets as A, extras as X
from game.fish import FISH
from game.economy import BAITS, capacity
from game.settings import RARITY_COLORS
from .base import Screen
from .widgets import Button, panel, card, slot, glass, price_pill, INK, WOOD, PARCH_D, GOOD, BAD, _vgrad

def fish_cell(surf, it, r, sel=False):
    f = FISH[it["id"]]; slot(surf, r, RARITY_COLORS[f.rarity], sel)
    im = A.fish_img(f, w=r.width - 14)
    if im.get_height() > r.height - 14: im = A.fish_img(f, h=r.height - 14)
    surf.blit(im, im.get_rect(center=r.center))

class CraftUI(Screen):
    def on_open(self): self.msg = ""; self.back = Button((960, 540, 160, 50), "Close", self.g.close); self.rows = []
    def do(self, r):
        if X.craft(self.g.save, r): self.g.audio.play("buy"); self.msg = "Crafted %d x %s!" % (r[6], BAITS[r[5]][0]); self.g.autosave()
        else: self.g.audio.play("error"); self.msg = "Missing ingredients"
    def event(self, e):
        self.back.event(e, self.g.audio)
        for b in self.rows: b.event(e, self.g.audio)
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_k): self.g.close()
    def draw(self, surf):
        self.draw_dim(surf); sv = self.g.save; panel(surf, (140, 90, 1000, 520), "Bait Workshop")
        A.text(surf, "Turn spare fish into bait. The cheapest matching fish are used first.", 20, (180, 130), color=INK, shadow=False, bold=False)
        while len(self.rows) < len(X.RECIPES): self.rows.append(Button((0, 0, 0, 0), "", lambda: None))
        self.rows = self.rows[:len(X.RECIPES)]
        for i, r in enumerate(X.RECIPES):
            y = 170 + i * 92; rc = pygame.Rect(180, y, 920, 80); card(surf, rc)
            ic = A.scaled("icon_worm", h=50); surf.blit(ic, ic.get_rect(center=(rc.left + 44, rc.centery)))
            A.text(surf, "%s  (x%d)" % (r[0], r[6]), 24, (rc.left + 92, rc.top + 8), color=INK, shadow=False)
            have = len(X._matching(sv, r[2])); ok = X.can_craft(sv, r)
            A.text(surf, "Needs: %s    You have %d matching" % (r[1], have), 18, (rc.left + 92, rc.top + 44), color=(60, 130, 60) if ok else (190, 70, 50), shadow=False)
            b = self.rows[i]; b.rect = pygame.Rect(rc.right - 160, rc.top + 15, 140, 50); b.label = "Craft"; b.cb = (lambda r=r: self.do(r)); b.enabled = ok; b.size = 22
            b.hover = b.rect.collidepoint(pygame.mouse.get_pos()); b.draw(surf)
        if self.msg: A.text(surf, self.msg, 22, (180, 570), color=INK, shadow=False)
        self.back.draw(surf)

INK_SOFT_ = (128, 92, 58)

class AquariumUI(Screen):
    def on_open(self):
        self.t = 0; self.msg = ""; self.tank_cells = []; self.bag_cells = []
        self.back = Button((1040, 600, 160, 48), "Close", self.g.close)
        self.collect = Button((110, 545, 200, 50), "Collect", self.do_collect, icon="icon_coin"); self.up = Button((330, 545, 330, 50), "", self.do_up, size=20)
    def do_collect(self):
        c = X.aq_collect(self.g.save); self.msg = "Collected %d coins" % c if c else "Nothing to collect yet"; self.g.audio.play("coin" if c else "error"); self.g.autosave()
    def do_up(self):
        sv = self.g.save; a = sv["aquarium"]
        if a["lvl"] >= len(X.AQ_COST): return
        c = X.AQ_COST[a["lvl"]]
        if sv["coins"] < c: self.msg = "Not enough coins"; self.g.audio.play("error"); return
        sv["coins"] -= c; a["lvl"] += 1; self.g.audio.play("buy"); self.g.autosave()
    def update(self, dt): self.t += dt
    def event(self, e):
        self.back.event(e, self.g.audio); self.collect.event(e, self.g.audio); self.up.event(e, self.g.audio)
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, r in self.bag_cells:
                if r.collidepoint(e.pos):
                    if X.aq_add(self.g.save, i): self.g.audio.play("splash"); self.g.autosave(); self.g.check_achievements()
                    else: self.msg = "Tank is full"; self.g.audio.play("error")
                    return
            for i, r in self.tank_cells:
                if r.collidepoint(e.pos):
                    if X.aq_remove(self.g.save, i): self.g.audio.play("click"); self.g.autosave()
                    else: self.msg = "Your bag is full"; self.g.audio.play("error")
                    return
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_a): self.g.close()
    def water(self, size):
        if getattr(self, "_w", None) is None or self._w.get_size() != size:
            w = _vgrad(size, (92, 190, 232), (22, 92, 160), 0)
            for i in range(0, size[0], 90):                                  # soft light rays
                ray = pygame.Surface((46, size[1]), pygame.SRCALPHA); ray.fill((255, 255, 255, 14)); w.blit(ray, (i + 20, 0))
            self._w = w
        return self._w
    def draw(self, surf):
        self.draw_dim(surf); sv = self.g.save; a = sv["aquarium"]; panel(surf, (80, 70, 1120, 600), "Aquarium")
        # ---- tank
        tank = pygame.Rect(110, 118, 640, 262); surf.blit(self.water(tank.size), tank)
        old = surf.get_clip(); surf.set_clip(tank)
        sand = A.scaled("tile_sand", w=64, h=34)
        for x in range(tank.left, tank.right, 64): surf.blit(sand, (x, tank.bottom - 34))
        for rx in (140, 300, 520, 690): surf.blit(A.scaled("reeds", h=70), (rx, tank.bottom - 100))
        for k in range(7):
            bx = tank.left + (k * 97 + 40) % tank.width; by = tank.bottom - 40 - ((self.t * (22 + k * 4) + k * 60) % (tank.height - 50))
            pygame.draw.circle(surf, (225, 245, 255), (bx + int(math.sin(self.t * 2 + k) * 5), int(by)), 3 + k % 3, 1)
        for i, it in enumerate(a["fish"]):
            f = FISH[it["id"]]; im = A.fish_img(f, w=76); sp = 30 + (i * 13) % 35; span = tank.width + 160
            dirn = 1 if i % 2 == 0 else -1; x = (self.t * sp * dirn + i * 97) % span - 80
            if dirn < 0: im = pygame.transform.flip(im, True, False)
            y = tank.top + 30 + (i * 53) % 140 + math.sin(self.t * 1.5 + i) * 10
            surf.blit(im, (tank.left + x, y))
        surf.set_clip(old)
        pygame.draw.rect(surf, (58, 33, 18), tank.inflate(10, 10), 6, border_radius=14)
        # ---- fish currently in the tank
        A.text(surf, "In tank  %d / %d" % (len(a["fish"]), X.aq_cap(sv)), 22, (110, 392), color=INK, shadow=False)
        A.text(surf, "click a fish to send it back to your bag", 16, (750, 398), anchor="topright", color=INK_SOFT_, shadow=False, bold=False)
        self.tank_cells = []
        for i, it in enumerate(a["fish"]):
            r = pygame.Rect(110 + (i % 10) * 64, 424 + (i // 10) * 64, 58, 58); self.tank_cells.append((i, r)); fish_cell(surf, it, r)
        if not a["fish"]: A.text(surf, "The tank is empty - add fish from your bag.", 19, (110, 440), color=INK_SOFT_, shadow=False, bold=False)
        if self.msg: A.text(surf, self.msg, 19, (110, 566), color=(190, 70, 50), shadow=False)
        # ---- actions
        self.collect.rect = pygame.Rect(110, 604, 190, 52); self.up.rect = pygame.Rect(316, 604, 306, 52)
        self.collect.draw(surf)
        if a["lvl"] < len(X.AQ_COST): self.up.label = "Upgrade tank (%d)" % X.AQ_COST[a["lvl"]]; self.up.enabled = True
        else: self.up.label = "Tank maxed"; self.up.enabled = False
        self.up.draw(surf)
        sr = pygame.Rect(638, 604, 112, 52); card(surf, sr)
        surf.blit(A.scaled("icon_coin", h=28), (sr.left + 12, sr.centery - 14)); A.text(surf, "Stash", 13, (sr.left + 48, sr.top + 6), color=INK_SOFT_, shadow=False, bold=False)
        A.text(surf, "%d" % int(a["stash"]), 22, (sr.left + 48, sr.top + 22), color=(130, 80, 0), shadow=False)
        # ---- bag
        bag = pygame.Rect(778, 108, 392, 478); card(surf, bag)
        A.text(surf, "Your bag", 24, (bag.left + 18, bag.top + 12), color=INK, shadow=False)
        A.text(surf, "click a fish to add it to the tank", 15, (bag.left + 18, bag.top + 44), color=INK_SOFT_, shadow=False, bold=False)
        self.bag_cells = []; cells = sv["fish_inv"][:30]
        for i, it in enumerate(cells):
            r = pygame.Rect(bag.left + 20 + (i % 5) * 72, bag.top + 78 + (i // 5) * 66, 62, 62); self.bag_cells.append((i, r)); fish_cell(surf, it, r)
        if len(sv["fish_inv"]) > 30: A.text(surf, "+%d more in your bag" % (len(sv["fish_inv"]) - 30), 16, (bag.centerx, bag.bottom - 22), anchor="center", color=INK_SOFT_, shadow=False, bold=False)
        if not sv["fish_inv"]: A.text(surf, "Catch some fish first!", 20, (bag.centerx, bag.centery), anchor="center", color=INK_SOFT_, shadow=False, bold=False)
        self.back.rect = pygame.Rect(1010, 604, 160, 52); self.back.draw(surf)

class TourneyUI(Screen):
    result = None
    def on_open(self):
        self.back = Button((790, 546, 160, 50), "Close", self.g.close); self.start = Button((540, 470, 200, 54), "Enter (%d)" % X.T_FEE, self.do_start, icon="icon_coin"); self.msg = ""
    def do_start(self):
        if X.tourney_start(self.g.save): self.g.audio.play("buy"); self.g.close(); self.g.hud.toast("Tournament started! 3 minutes - biggest haul wins", (255, 200, 80)); self.g.autosave()
        else: self.msg = "Not enough coins"; self.g.audio.play("error")
    def event(self, e):
        self.back.event(e, self.g.audio)
        if self.result is None and not self.g.save.get("tourney"): self.start.event(e, self.g.audio)
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_t): self.g.close(); TourneyUI.result = None
    def draw(self, surf):
        self.draw_dim(surf); sv = self.g.save; panel(surf, (300, 100, 680, 520), "Fishing Tournament")
        if TourneyUI.result:
            r = TourneyUI.result; A.text(surf, "Final results", 30, (640, 150), anchor="center", color=INK, shadow=False)
            for i, (n, sc, me) in enumerate(r["rows"]):
                A.text(surf, "%d.  %s" % (i + 1, n), 26, (400, 210 + i * 46), color=(190, 90, 20) if me else INK, shadow=False)
                A.text(surf, "%d pts" % sc, 26, (880, 210 + i * 46), anchor="topright", color=(190, 90, 20) if me else INK, shadow=False)
            msg = ("You placed #%d and won %d coins!" % (r["rank"], r["prize"])) if r["prize"] else "You placed #%d. Better luck next time!" % r["rank"]
            A.text(surf, msg, 24, (640, 430), anchor="center", color=INK, shadow=False)
            if r["rank"] == 1: surf.blit(A.scaled("icon_trophy", h=70), (610, 460))
        elif sv.get("tourney"):
            A.text(surf, "A tournament is in progress - go fish!", 24, (640, 300), anchor="center", color=INK, shadow=False)
        else:
            for i, t in enumerate(["Compete against 3 rival anglers for 3 minutes.", "Your score is the coin value of every fish you catch.", "Entry fee: %d coins" % X.T_FEE,
                                   "Prizes: 1st %d  |  2nd %d  |  3rd 75 coins" % (300 + 40 * sv["level"], 150 + 20 * sv["level"]), "Wins so far: %d" % sv["stats"].get("tourney_wins", 0)]):
                A.text(surf, t, 22, (640, 170 + i * 44), anchor="center", color=INK, shadow=False)
            self.start.enabled = sv["coins"] >= X.T_FEE; self.start.draw(surf)
            if self.msg: A.text(surf, self.msg, 20, (640, 540), anchor="center", color=(190, 70, 50), shadow=False)
        self.back.draw(surf)
