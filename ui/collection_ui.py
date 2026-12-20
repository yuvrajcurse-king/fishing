import pygame
from game import assets as A
from game.fish import FISH_LIST
from game.settings import RARITY_COLORS
from .base import Screen
from .widgets import Button, panel, INK, PARCH_D, card, slot, rarity_tag, INK_SOFT, _blend_rect as _blend

class CollectionUI(Screen):
    def on_open(self):
        self.sel = 0; self.cells = []; self.back = Button((1040, 610, 160, 48), "Close", self.g.close)
    def event(self, e):
        self.back.event(e, self.g.audio)
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, r in self.cells:
                if r.collidepoint(e.pos): self.sel = i; self.g.audio.play("click")
        if e.type == pygame.KEYDOWN:
            if e.key in (pygame.K_ESCAPE, pygame.K_c): self.g.close()
            n = len(FISH_LIST)
            if e.key == pygame.K_RIGHT: self.sel = (self.sel + 1) % n
            if e.key == pygame.K_LEFT: self.sel = (self.sel - 1) % n
            if e.key == pygame.K_DOWN: self.sel = (self.sel + 6) % n
            if e.key == pygame.K_UP: self.sel = (self.sel - 6) % n
    def draw(self, surf):
        self.draw_dim(surf); col = self.g.save["collection"]
        panel(surf, (60, 60, 1160, 610), "Fish Collection")
        A.text(surf, "Discovered %d / %d" % (len(col), len(FISH_LIST)), 22, (100, 90), color=INK, shadow=False)
        self.cells = []; cs = 100
        for i, f in enumerate(FISH_LIST):
            r = pygame.Rect(100 + (i % 6) * (cs + 8), 130 + (i // 6) * (cs + 8), cs, cs); self.cells.append((i, r))
            known = f.id in col
            slot(surf, r)
            if not known: _blend(surf, (10, 10, 20, 110), r, 10)
            im = A.fish_img(f, w=80) if known else A.silhouette(f, 40)
            if known and im.get_height() > 70: im = A.fish_img(f, h=60)
            if not known:
                im = A.silhouette(f, 48)
                if im.get_width() > 86: im = pygame.transform.smoothscale(im, (86, max(10, int(im.get_height() * 86 / im.get_width()))))
            surf.blit(im, im.get_rect(center=r.center))
            pygame.draw.rect(surf, RARITY_COLORS[f.rarity] if known else (90, 90, 100), r, 4 if i == self.sel else 2, border_radius=10)
            if i == self.sel: pygame.draw.rect(surf, (255, 255, 255), r.inflate(6, 6), 2, border_radius=12)
        f = FISH_LIST[self.sel]; known = f.id in col; dp = pygame.Rect(790, 110, 400, 480)
        card(surf, dp)
        if known:
            im = A.fish_img(f, w=170) if A.fish_img(f).get_width() >= A.fish_img(f).get_height() else A.fish_img(f, h=110)
            surf.blit(im, im.get_rect(center=(dp.centerx, dp.top + 80)))
            y = dp.top + 160; A.text(surf, f.name, 30, (dp.centerx, y), anchor="midtop", color=INK, shadow=False); y += 42
            rarity_tag(surf, f.rarity, RARITY_COLORS[f.rarity], (dp.centerx, y), 20); y += 40
            rows = ["Habitat: %s" % f.habitat, "Weight: %.2f - %.2f kg" % (f.wmin, f.wmax), "Sell price: ~%d coins" % f.price,
                    "Difficulty: %d%%" % int(f.difficulty * 100), "Active: %s" % ("All day" if len(f.times) == 4 else ", ".join(f.times)),
                    "Caught: %d   Best: %.2f kg" % (col[f.id]["count"], col[f.id]["best"])]
            for t in rows: A.text(surf, t, 19, (dp.left + 24, y), color=INK, shadow=False); y += 27
            for l in A.wrap(f.desc, 18, 350): A.text(surf, l, 18, (dp.left + 24, y + 6), color=INK_SOFT, shadow=False, bold=False); y += 24
        else:
            sil = A.silhouette(f, 90); surf.blit(sil, sil.get_rect(center=(dp.centerx, dp.top + 80)))
            A.text(surf, "???", 34, (dp.centerx, dp.top + 170), anchor="midtop", color=INK, shadow=False)
            rarity_tag(surf, f.rarity, RARITY_COLORS[f.rarity], (dp.centerx, dp.top + 216), 20)
            A.text(surf, "Habitat: %s" % f.habitat, 20, (dp.centerx, dp.top + 252), anchor="midtop", color=INK, shadow=False)
            A.text(surf, "Catch it to learn more!", 20, (dp.centerx, dp.top + 300), anchor="midtop", color=(110, 80, 50), shadow=False)
        st = self.g.save["stats"]
        A.text(surf, "Caught %d  |  Coins earned %d  |  Largest: %.2f kg %s" % (st["caught"], st["coins_earned"], st["largest"], st["largest_name"]), 18, (100, 628), color=INK, shadow=False)
        self.back.draw(surf)
