import pygame
from game import assets as A
from game.economy import RODS, BAITS, EQUIPMENT, BOATS, STORAGE
from .base import Screen
from .widgets import Button, panel, INK, WOOD, PARCH_D, card, slot, price_pill, INK_SOFT

class ShopUI(Screen):
    TABS = ["Rods", "Bait", "Gear", "Boats", "Storage", "Pets"]
    def on_open(self):
        self.tab = 0; self.msg = ""
        self.back = Button((1010, 606, 160, 50), "Close", self.g.close)
        self.tabbtns = [Button((110 + i * 150, 96, 140, 42), t, (lambda i=i: self.set_tab(i)), size=22) for i, t in enumerate(self.TABS)]
        self.rows = []
    def set_tab(self, i): self.tab = i; self.msg = ""
    def entries(self):
        sv = self.g.save; out = []
        if self.tab == 0:
            for k, d in RODS.items():
                owned = k in sv["owned_rods"]
                out.append((d[0], d[7], d[1], d[2], "icon_rod", owned, lambda k=k: self.buy_rod(k), "Owned" if owned else "Buy"))
        elif self.tab == 1:
            for k, d in BAITS.items():
                out.append((d[0] + " x5", d[4] + "  (You have %d)" % sv["baits"].get(k, 0), d[1], 1, "icon_worm", False, lambda k=k: self.buy_bait(k), "Buy"))
        elif self.tab == 2:
            for k, d in EQUIPMENT.items():
                owned = k in sv["equipment"]; out.append((d[0], d[3], d[1], d[2], "icon_chest" if k != "lantern" else "icon_bolt", owned, lambda k=k: self.buy_gear(k), "Owned" if owned else "Buy"))
        elif self.tab == 3:
            for i in range(1, len(BOATS)):
                n, p, lv = BOATS[i]; owned = sv["boat"] >= i
                d = "Wider casts and +%d%% rarity luck. %s" % (10 * i, "Needed for Deep Ocean." if i == 1 else "")
                out.append((n, d, p, lv, "icon_map", owned, lambda i=i: self.buy_boat(i), "Owned" if owned else "Buy"))
        elif self.tab == 5:
            from game.extras import PETS
            for k, d in PETS.items():
                owned = k in sv["pets"]; out.append((d[0], d[3] + ("  (Active)" if sv["pet"] == k else ""), d[1], d[2], "icon_heart", owned, (lambda k=k: self.buy_pet(k)), "Owned" if owned else "Adopt"))
        else:
            for i in range(1, len(STORAGE)):
                cap, p = STORAGE[i]; owned = sv["storage_lvl"] >= i
                out.append(("Storage Lv %d" % i, "Fish bag holds %d fish." % cap, p, 1 + i * 2 - 1, "icon_bucket", owned, lambda i=i: self.buy_storage(i), "Owned" if owned else "Upgrade"))
        return out
    def pay(self, price, lvl):
        sv = self.g.save
        if sv["level"] < lvl: self.msg = "Requires level %d" % lvl; self.g.audio.play("error"); return False
        if sv["coins"] < price: self.msg = "Not enough coins"; self.g.audio.play("error"); return False
        sv["coins"] -= price; self.g.audio.play("buy"); self.msg = "Purchased!"; self.g.autosave(); return True
    def buy_rod(self, k):
        d = RODS[k]
        if self.pay(d[1], d[2]): self.g.save["owned_rods"].append(k); self.g.save["rod"] = k
    def buy_bait(self, k):
        d = BAITS[k]
        if self.pay(d[1], 1): self.g.save["baits"][k] = self.g.save["baits"].get(k, 0) + 5; self.g.save["bait"] = k
    def buy_pet(self, k):
        from game.extras import PETS
        d = PETS[k]
        if self.pay(d[1], d[2]): self.g.save["pets"].append(k); self.g.save["pet"] = k
    def buy_gear(self, k):
        d = EQUIPMENT[k]
        if self.pay(d[1], d[2]): self.g.save["equipment"].append(k)
    def buy_boat(self, i):
        n, p, lv = BOATS[i]
        if self.g.save["boat"] != i - 1: self.msg = "Buy the previous boat first"; self.g.audio.play("error"); return
        if self.pay(p, lv): self.g.save["boat"] = i
    def buy_storage(self, i):
        if self.g.save["storage_lvl"] != i - 1: self.msg = "Buy the previous upgrade first"; self.g.audio.play("error"); return
        if self.pay(STORAGE[i][1], 1 + i * 2 - 1): self.g.save["storage_lvl"] = i
    def event(self, e):
        self.back.event(e, self.g.audio)
        for b in self.tabbtns: b.event(e, self.g.audio)
        for b in self.rows: b.event(e, self.g.audio)
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_s): self.g.close()
    def draw(self, surf):
        self.draw_dim(surf); sv = self.g.save
        panel(surf, (80, 70, 1120, 600), "Shop")
        for i, b in enumerate(self.tabbtns): b.color = (252, 188, 98) if i == self.tab else (160, 96, 46); b.draw(surf)
        price_pill(surf, sv["coins"], (1040, 118), 24)
        entries = self.entries(); y = 160
        # keep existing button objects stable so mouse down/up works across frames
        while len(self.rows) < len(entries): self.rows.append(Button((0, 0, 0, 0), "", lambda: None))
        self.rows = self.rows[:len(entries)]
        for i, (name, desc, price, lvl, icon, owned, cb, label) in enumerate(entries):
            r = pygame.Rect(110, y, 1060, 78); card(surf, r); slot(surf, pygame.Rect(r.left + 12, r.top + 10, 58, 58))
            ic = A.scaled(icon, h=44); surf.blit(ic, ic.get_rect(center=(r.left + 41, r.top + 39)))
            A.text(surf, name, 24, (r.left + 96, r.top + 8), color=INK, shadow=False)
            A.text(surf, desc, 16, (r.left + 96, r.top + 44), color=INK_SOFT, shadow=False, bold=False)
            if not owned:
                locked = sv["level"] < lvl
                A.text(surf, ("Lv %d" % lvl) if lvl > 1 else "", 20, (r.right - 330, r.centery), anchor="midright", color=(200, 60, 40) if locked else INK, shadow=False)
                price_pill(surf, price, (r.right - 318, r.centery), 22, sv["coins"] >= price)
            b = self.rows[i]; b.rect = pygame.Rect(r.right - 150, r.top + 14, 130, 50); b.label = label; b.cb = cb; b.enabled = (not owned); b.size = 22
            b.hover = b.rect.collidepoint(pygame.mouse.get_pos()); b.draw(surf); y += 86
        if self.msg: A.text(surf, self.msg, 22, (110, 612), color=INK, shadow=False)
        self.back.draw(surf)
