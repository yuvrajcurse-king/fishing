import math, pygame
from game import assets as A
from .base import Screen
from .widgets import Button, panel, glass, GREEN, RED, dim

class MainMenu(Screen):
    def on_open(self):
        g = self.g; self.t = 0.0; self.confirm = False
        cont = g.has_save
        labels = [("Play", self.new_game, True, "icon_rod", GREEN), ("Continue", g.continue_game, cont, "icon_hook", None),
                  ("How to Play", lambda: g.open("guide"), True, "icon_book", None), ("Fish Collection", lambda: g.open("collection"), True, "icon_bucket", None),
                  ("Settings", lambda: g.open("settings"), True, "icon_gear", None), ("Credits", lambda: g.open("credits"), True, "icon_star", None),
                  ("Exit", g.quit, True, None, RED)]
        self.buttons = []
        for i, (l, cb, en, ic, col) in enumerate(labels):
            kw = {"color": col} if col else {}
            self.buttons.append(Button((480, 346 + i * 48, 320, 42), l, cb, icon=ic, enabled=en, size=24, **kw))
        self.yes = Button((520, 400, 110, 48), "Yes", self.do_new); self.no = Button((650, 400, 110, 48), "No", self.cancel)
        self.bg = None
    def new_game(self):
        if self.g.has_save: self.confirm = True
        else: self.do_new()
    def do_new(self): self.confirm = False; self.g.new_game()
    def cancel(self): self.confirm = False
    def event(self, e):
        if self.confirm: self.yes.event(e, self.g.audio); self.no.event(e, self.g.audio); return
        for b in list(self.buttons): b.event(e, self.g.audio)
    def update(self, dt): self.t += dt
    def draw(self, surf):
        if self.bg is None:
            from game.scene_play import make_band
            self.bg = make_band("bg_day"); self.sun = make_band("bg_sunset", y0=22)
            import random; rnd = random.Random(5); self.sh = pygame.Surface((1280, 340), pygame.SRCALPHA)
            for _ in range(170):
                x, y, w = rnd.randint(0, 1280), rnd.randint(0, 335), rnd.randint(14, 60)
                pygame.draw.line(self.sh, (255, 255, 255, rnd.randint(40, 110)), (x, y), (x + w, y), 2)
        surf.blit(self.bg, (0, 0)); a = (math.sin(self.t * 0.25) + 1) / 2 * 0.55
        self.sun.set_alpha(int(255 * a)); surf.blit(self.sun, (0, 0))
        o = int(self.t * 22) % 1280; surf.blit(self.sh, (o - 1280, 390)); surf.blit(self.sh, (o, 390))
        # drifting fish jump
        lg = A.scaled("logo", w=500); surf.blit(lg, lg.get_rect(midtop=(640, 14 + int(math.sin(self.t * 1.5) * 4))))
        if self.g.save["settings"]["animations"]:
            ph = (self.t % 8) / 8
            if ph < 0.22:
                u = ph / 0.22; fj = A.scaled("fx_fishjump", h=80)
                # keep the jump in the left water area so it doesn't overlap menu buttons
                surf.blit(fj, (90 + u * 120, 620 - math.sin(u * math.pi) * 90))
        glass(surf, (462, 330, 356, 356), alpha=120, radius=22)
        for b in self.buttons: b.draw(surf)
        A.text(surf, "v1.0", 16, (1268, 700), anchor="bottomright", color=(255, 255, 255), bold=False)
        if self.confirm:
            dim(surf); panel(surf, (400, 270, 480, 200), "New Game")
            A.text(surf, "Start over? Your saved game will be erased.", 22, (640, 350), anchor="center", color=(80, 45, 25), shadow=False, bold=False)
            self.yes.draw(surf); self.no.draw(surf)
