import pygame
from game import assets as A
from game.locations import LOCATIONS, LOC
from game.achievements import ACH
from game.economy import xp_needed
from .base import Screen
from .widgets import Button, panel, bar, INK, PARCH_D, WOOD, card

class PauseUI(Screen):
    def on_open(self):
        g = self.g
        items = [("Resume", g.close), ("How to Play", lambda: g.open("guide")), ("Quests", lambda: g.open("quests")),
                 ("Aquarium", lambda: g.open("aquarium")), ("Bait Workshop", lambda: g.open("craft")), ("Tournament", lambda: g.open("tourney")),
                 ("Progress", lambda: g.open("progress")), ("Settings", lambda: g.open("settings")), ("Photo", g.photo),
                 ("Save Game", self.save), ("Main Menu", g.to_menu)]
        self.buttons = [Button((330 + (i // 6) * 320, 205 + (i % 6) * 58, 300, 48), l, cb) for i, (l, cb) in enumerate(items)]; self.msg = ""
    def save(self): self.g.autosave(); self.msg = "Game saved!"
    def event(self, e):
        super().event(e)
        if e.type == pygame.KEYDOWN and e.key == pygame.K_p: self.g.open("progress")
    def draw(self, surf):
        self.draw_dim(surf); panel(surf, (300, 140, 680, 470), "Paused"); super().draw(surf)
        if self.msg: A.text(surf, self.msg, 20, (640, 575), anchor="center", color=INK, shadow=False)

class MapUI(Screen):
    def on_open(self):
        self.msg = ""; self.back = Button((1010, 606, 160, 50), "Close", self.g.close); self.rows = []
    def travel(self, l):
        sv = self.g.save
        if l.id in sv["unlocked"]: sv["location"] = l.id; self.g.audio.play("click"); self.g.close(); self.g.autosave(); return
        if sv["level"] < l.unlock_level: self.msg = "Requires level %d" % l.unlock_level; self.g.audio.play("error"); return
        if l.id == "ocean" and sv["boat"] < 1: self.msg = "You need a boat (see the Shop)"; self.g.audio.play("error"); return
        if sv["coins"] < l.unlock_cost: self.msg = "Not enough coins"; self.g.audio.play("error"); return
        sv["coins"] -= l.unlock_cost; sv["unlocked"].append(l.id); sv["location"] = l.id; self.g.audio.play("buy"); self.g.close(); self.g.autosave()
        self.g.hud.toast("Unlocked %s!" % l.name, (120, 220, 255))
    def event(self, e):
        self.back.event(e, self.g.audio)
        for b in self.rows: b.event(e, self.g.audio)
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_m): self.g.close()
    def draw(self, surf):
        self.draw_dim(surf); sv = self.g.save; panel(surf, (80, 70, 1120, 600), "World Map"); y = 120
        # keep buttons stable across frames so clicks register
        while len(self.rows) < len(LOCATIONS): self.rows.append(Button((0, 0, 0, 0), "", lambda: None))
        self.rows = self.rows[:len(LOCATIONS)]
        for i, l in enumerate(LOCATIONS):
            r = pygame.Rect(110, y, 1060, 88); cur = sv["location"] == l.id; unl = l.id in sv["unlocked"]
            card(surf, r, selected=cur)
            A.text(surf, l.name, 26, (r.left + 20, r.top + 8), color=INK, shadow=False)
            A.text(surf, l.blurb, 18, (r.left + 20, r.top + 42), color=(110, 80, 50), shadow=False, bold=False)
            req = "Unlocked" if unl else "Lv %d  +  %d coins%s" % (l.unlock_level, l.unlock_cost, "  +  boat" if l.id == "ocean" else "")
            A.text(surf, req, 18, (r.left + 20, r.top + 64), color=(60, 130, 60) if unl else (190, 70, 50), shadow=False)
            lab = "Here" if cur else ("Travel" if unl else "Unlock")
            b = self.rows[i]; b.rect = pygame.Rect(r.right - 150, r.top + 17, 130, 54); b.label = lab; b.cb = (lambda l=l: self.travel(l)); b.enabled = (not cur); b.size = 22
            b.hover = b.rect.collidepoint(pygame.mouse.get_pos()); b.draw(surf); y += 96
        if self.msg: A.text(surf, self.msg, 22, (110, 612), color=INK, shadow=False)
        self.back.draw(surf)

class ProgressUI(Screen):
    def on_open(self): self.back = Button((120, 606, 160, 50), "Back", self.g.close)
    def event(self, e):
        self.back.event(e, self.g.audio)
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_p): self.g.close()
    def draw(self, surf):
        self.draw_dim(surf); sv = self.g.save; st = sv["stats"]
        panel(surf, (80, 70, 1120, 600), "Progress")
        A.text(surf, "Level %d" % sv["level"], 30, (120, 110), color=INK, shadow=False)
        bar(surf, (120, 152, 360, 22), sv["xp"] / xp_needed(sv["level"]), (90, 170, 255)); A.text(surf, "%d / %d XP" % (sv["xp"], xp_needed(sv["level"])), 16, (300, 163), anchor="center")
        rows = [("Total fish caught", st["caught"]), ("Total coins earned", st["coins_earned"]), ("Largest fish", "%.2f kg %s" % (st["largest"], st["largest_name"])),
                ("Fish escaped", st["escaped"]), ("Perfect catches", st["perfect"]), ("Species discovered", "%d / 21" % len(sv["collection"])),
                ("Rare+ discoveries", sum(1 for k in sv["collection"] if k in __import__("game.fish", fromlist=["FISH"]).FISH and __import__("game.fish", fromlist=["FISH"]).FISH[k].rarity not in ("Common", "Uncommon"))),
                ("Play time", "%d min" % (sv["play_time"] // 60))]
        for i, (a, b) in enumerate(rows):
            A.text(surf, a, 21, (120, 210 + i * 40), color=INK, shadow=False); A.text(surf, b, 21, (470, 210 + i * 40), anchor="topright", color=(120, 60, 20), shadow=False)
        A.text(surf, "Achievements", 28, (560, 110), color=INK, shadow=False)
        for i, (aid, name, desc, fn, rw) in enumerate(ACH):
            done = aid in sv["achievements"]; r = pygame.Rect(560, 148 + i * 42, 600, 38)
            card(surf, r, selected=done, radius=8)
            ic = A.scaled("icon_trophy" if done else "icon_star", h=28)
            if not done: ic = ic.copy(); ic.set_alpha(90)
            surf.blit(ic, (r.left + 10, r.top + 5)); A.text(surf, name, 17, (r.left + 52, r.top + 2), color=INK if done else (130, 120, 110), shadow=False)
            A.text(surf, desc + "  (+%d)" % rw, 13, (r.left + 52, r.top + 20), color=(110, 80, 50), shadow=False, bold=False)
        self.back.draw(surf)

class CreditsUI(Screen):
    def on_open(self): self.back = Button((560, 600, 160, 48), "Back", self.g.close); self.t = 0
    def event(self, e):
        self.back.event(e, self.g.audio)
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: self.g.close()
    def draw(self, surf):
        self.draw_dim(surf); panel(surf, (340, 100, 600, 480), "Credits")
        lg = A.scaled("logo", w=300); surf.blit(lg, lg.get_rect(midtop=(640, 130)))
        lines = [
            "A cozy fishing adventure",
            "",
            "Made by Yuvraj And Meityunjay",
            "",
            "Game design & code: built with Python + Pygame",
            "Pixel art: Fishing Tales asset sheet",
            "Music & sounds: generated in-game",
            "",
            "Thanks for playing!",
        ]
        for i, t in enumerate(lines):
            A.text(surf, t, 22, (640, 340 + i * 30), anchor="center", color=INK, shadow=False)
        self.back.draw(surf)


class QuestUI(Screen):
    def on_open(self):
        from game import quests; quests.ensure(self.g.save); self.back = Button((900, 548, 160, 50), "Close", self.g.close)
    def event(self, e):
        self.back.event(e, self.g.audio)
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_q): self.g.close()
    def draw(self, surf):
        self.draw_dim(surf); sv = self.g.save; panel(surf, (200, 100, 880, 520), "Quest Board")
        for i, q in enumerate(sv["quests"]):
            r = pygame.Rect(240, 160 + i * 100, 800, 86); card(surf, r)
            A.text(surf, q["text"], 24, (r.left + 20, r.top + 10), color=INK, shadow=False)
            bar(surf, (r.left + 20, r.top + 50, 480, 20), q["p"] / q["goal"], (110, 200, 90)); A.text(surf, "%d / %d" % (min(q["p"], q["goal"]), q["goal"]), 16, (r.left + 260, r.top + 60), anchor="center")
            surf.blit(A.scaled("icon_coin", h=30), (r.right - 170, r.top + 28)); A.text(surf, "+%d" % q["reward"], 26, (r.right - 132, r.top + 28), color=(130, 80, 0), shadow=False)
        A.text(surf, "Streak %d (best %d)   |   Treasure chests found: %d" % (sv["streak"], sv["best_streak"], sv["treasures"]), 20, (240, 470), color=INK, shadow=False)
        A.text(surf, "Rewards are paid automatically when a quest is completed.", 18, (240, 505), color=(110, 80, 50), shadow=False, bold=False)
        self.back.draw(surf)


class GuideUI(Screen):
    SECTIONS = [
        ("Goal", [
            "Catch fish, earn coins and XP, and unlock new locations.",
            "Sell your catch in the Inventory, then buy better gear in the Shop.",
        ]),
        ("How to fish", [
            "1. Press SPACE to cast your line.",
            "2. Wait for the \"!\" bite marker, then press SPACE quickly to hook the fish.",
            "3. Hold SPACE to move the green reel zone onto the fish icon.",
            "4. Keep the fish inside the zone until the reel bar fills. If it empties, the fish escapes.",
        ]),
        ("Tips", [
            "Better rods make reeling easier. Better bait attracts rarer fish and faster bites.",
            "Catch streaks give bonus XP. Rare fish are worth more at night or in harder locations.",
            "Treasure chests can appear after a catch with coins, bait or a jackpot.",
        ]),
        ("Controls", [
            "SPACE  cast / hook / hold to reel      B  change bait      M  map",
            "I  inventory / sell      S  shop      C  fish collection      P  progress",
            "Q  quests      A  aquarium      K  bait workshop      T  tournament",
            "F12  photo (saves a clean screenshot)      ESC  pause      F11  fullscreen",
        ]),
    ]

    def on_open(self):
        self.back = Button((560, 610, 160, 46), "Back", self.g.close)

    def event(self, e):
        self.back.event(e, self.g.audio)
        if e.type == pygame.KEYDOWN and e.key in (pygame.K_ESCAPE, pygame.K_h, pygame.K_F1):
            self.g.close()

    def draw(self, surf):
        self.draw_dim(surf); panel(surf, (90, 60, 1100, 610), "How to Play")
        y = 100
        for title, lines in self.SECTIONS:
            A.text(surf, title, 25, (130, y), color=(120, 60, 20), shadow=False)
            y += 30
            for line in lines:
                A.text(surf, line, 19, (150, y), color=INK, shadow=False, bold=False)
                y += 25
            y += 6
        A.text(surf, "Tip: open this guide anytime from the Pause menu.", 18, (640, 590), anchor="center", color=(110, 80, 50), shadow=False, bold=False)
        self.back.draw(surf)
