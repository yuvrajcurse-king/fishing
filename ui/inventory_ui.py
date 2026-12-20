import pygame
from game import assets as A
from game.economy import RODS, BAITS, EQUIPMENT, capacity
from game.fish import FISH
from game.settings import RARITY_COLORS
from game import inventory as inv
from .base import Screen
from .widgets import Button, panel, INK, WOOD, WOOD_D, PARCH_D, card, slot, rarity_tag, INK_SOFT

class InventoryUI(Screen):
    TABS = ["Fish", "Rods", "Bait", "Gear", "Pets"]
    def on_open(self):
        self.tab = 0; self.sel = -1; self.scroll = 0; self.cells = []; self.msg = ""
        self.back = Button((1010, 606, 160, 50), "Close", self.g.close)
        self.tabbtns = [Button((110 + i * 150, 96, 140, 42), t, (lambda i=i: self.set_tab(i)), size=22) for i, t in enumerate(self.TABS)]
        self.sell = Button((860, 500, 160, 48), "Sell", self.do_sell, icon="icon_coin")
        self.sellall = Button((860, 556, 160, 48), "Sell All", self.do_sell_all)
        self.equip = Button((860, 500, 160, 48), "Use", self.do_equip)
    def set_tab(self, i): self.tab = i; self.sel = -1; self.scroll = 0; self.msg = ""
    def do_sell(self):
        if self.tab == 0 and self.sel >= 0:
            v = inv.sell_index(self.g.save, self.sel); self.g.audio.play("coin"); self.msg = "Sold for %d coins" % v; self.sel = -1; self.g.autosave()
    def do_sell_all(self):
        v = inv.sell_all(self.g.save)
        if v: self.g.audio.play("coin"); self.msg = "Sold everything for %d coins" % v; self.sel = -1; self.g.autosave()
    def items(self):
        sv = self.g.save
        if self.tab == 1: return [("rod", r) for r in sv["owned_rods"]]
        if self.tab == 2: return [("bait", b) for b in sv["baits"] if sv["baits"][b] > 0]
        if self.tab == 3: return [("gear", e) for e in sv["equipment"]]
        if self.tab == 4: return [("pet", p) for p in sv["pets"]]
        return [("fish", i) for i in range(len(sv["fish_inv"]))]
    def do_equip(self):
        its = self.items(); sv = self.g.save
        if 0 <= self.sel < len(its):
            k, v = its[self.sel]
            if k == "rod": sv["rod"] = v
            elif k == "bait": sv["bait"] = v
            elif k == "pet": sv["pet"] = "" if sv["pet"] == v else v
            self.g.audio.play("click"); self.g.autosave()
    def event(self, e):
        self.back.event(e, self.g.audio)
        for b in self.tabbtns: b.event(e, self.g.audio)
        if self.tab == 0: self.sell.event(e, self.g.audio); self.sellall.event(e, self.g.audio)
        elif self.tab in (1, 2, 4): self.equip.event(e, self.g.audio)
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
            for i, r in self.cells:
                if r.collidepoint(e.pos): self.sel = i; self.g.audio.play("click")
        if e.type == pygame.MOUSEWHEEL: self.scroll = max(0, self.scroll - e.y)
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_i): self.g.close()
    def draw(self, surf):
        self.draw_dim(surf); sv = self.g.save
        panel(surf, (80, 70, 1120, 600), "Inventory")
        for i, b in enumerate(self.tabbtns): b.color = (252, 188, 98) if i == self.tab else (160, 96, 46); b.draw(surf)
        its = self.items(); self.cells = []
        gx, gy, cs, cols = 110, 158, 84, 8
        rows_vis = 5; start = self.scroll * cols
        for n, (k, v) in enumerate(its[start:start + cols * rows_vis]):
            idx = start + n; r = pygame.Rect(gx + (n % cols) * (cs + 6), gy + (n // cols) * (cs + 6), cs, cs)
            self.cells.append((idx, r))
            slot(surf, r, None, idx == self.sel)
            if k == "fish":
                it = sv["fish_inv"][v]; f = FISH[it["id"]]; im = A.fish_img(f, w=66) if A.fish_img(f).get_width() >= A.fish_img(f).get_height() else A.fish_img(f, h=54)
                if im.get_height() > 58: im = A.fish_img(f, h=52)
                surf.blit(im, im.get_rect(center=r.center)); pygame.draw.rect(surf, RARITY_COLORS[f.rarity], r, 3, border_radius=10)
            elif k == "rod": im = A.scaled("icon_rod", h=60); surf.blit(im, im.get_rect(center=r.center))
            elif k == "bait":
                im = A.scaled("icon_worm", h=48); surf.blit(im, im.get_rect(center=r.center - pygame.Vector2(0, 6)))
                A.text(surf, "x%d" % sv["baits"][v], 18, (r.right - 6, r.bottom - 4), anchor="bottomright")
            elif k == "pet":
                from game import pets; im = pets.sprite(v, 4); surf.blit(im, im.get_rect(center=r.center))
            else: im = A.scaled("icon_chest", h=54); surf.blit(im, im.get_rect(center=r.center))
            if (k == "rod" and v == sv["rod"]) or (k == "bait" and v == sv["bait"]) or (k == "pet" and v == sv["pet"]):
                pygame.draw.circle(surf, (40, 110, 50), (r.left + 15, r.top + 15), 11); pygame.draw.circle(surf, (120, 235, 110), (r.left + 15, r.top + 15), 11, 2); A.text(surf, "E", 15, (r.left + 15, r.top + 15), anchor="center")
        if not its: A.text(surf, "Nothing here yet.", 24, (470, 330), anchor="center", color=INK_SOFT, shadow=False)
        if len(its) > cols * rows_vis: A.text(surf, "Mouse wheel to scroll  (%d items)" % len(its), 16, (500, 628), anchor="topleft", color=INK_SOFT, shadow=False, bold=False)
        if self.tab == 0: A.text(surf, "Fish bag: %d / %d" % (len(sv["fish_inv"]), capacity(sv)), 22, (110, 624), color=INK, shadow=False)
        # description pane
        dp = pygame.Rect(840, 150, 330, 340); card(surf, dp)
        its_ = its
        if 0 <= self.sel < len(its_):
            k, v = its_[self.sel]; y = dp.top + 12
            if k == "fish":
                it = sv["fish_inv"][v]; f = FISH[it["id"]]
                lines = [(f.name, 26, INK), (f.rarity, 20, RARITY_COLORS[f.rarity]), ("Weight %.2f kg" % it["w"], 20, INK), ("Value %d coins" % it["v"], 20, INK)] + [(l, 17, INK) for l in A.wrap(f.desc, 17, 300)]
            elif k == "rod":
                d = RODS[v]; lines = [(d[0], 26, INK), ("Cast %.1fx  Bite %.1fx" % (d[3], d[4]), 18, INK), ("Control %.1fx  Strength %.1fx" % (d[5], d[6]), 18, INK)] + [(l, 17, INK) for l in A.wrap(d[7], 17, 300)]
            elif k == "bait":
                d = BAITS[v]; lines = [(d[0], 26, INK), ("Rarity luck +%d%%" % int(d[2] * 100), 18, INK), ("Bite speed %.1fx" % d[3], 18, INK)] + [(l, 17, INK) for l in A.wrap(d[4], 17, 300)]
            elif k == "pet":
                from game.extras import PETS; d = PETS[v]; lines = [(d[0], 26, INK)] + [(l, 17, INK) for l in A.wrap(d[3], 17, 300)]
            else:
                d = EQUIPMENT[v]; lines = [(d[0], 26, INK)] + [(l, 17, INK) for l in A.wrap(d[3], 17, 300)]
            for t, s, c in lines:
                if t in RARITY_COLORS and c == RARITY_COLORS[t]: rarity_tag(surf, t, c, (dp.left + 14, y), 18, "topleft"); y += 36; continue
                A.text(surf, t, s, (dp.left + 14, y), color=c, shadow=False, bold=(s >= 20)); y += s + 8
        else: A.text(surf, "Select an item", 20, dp.center, anchor="center", color=INK, shadow=False)
        if self.tab == 0:
            self.sell.enabled = self.sel >= 0; self.sell.draw(surf); self.sellall.enabled = bool(sv["fish_inv"]); self.sellall.draw(surf)
        elif self.tab in (1, 2, 4):
            self.equip.label = "Equip" if self.tab in (1, 4) else "Use"; self.equip.enabled = self.sel >= 0; self.equip.draw(surf)
        if self.msg: A.text(surf, self.msg, 20, (860, 620), color=INK, shadow=False)
        self.back.draw(surf)
