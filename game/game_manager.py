"""Top-level game controller: window, scenes, save/load, main loop."""
import sys, pygame
from .settings import WIDTH, HEIGHT, FPS, TITLE, resource_path, save_dir
from .save_manager import SaveManager, DEFAULT
from .audio import Audio
from . import assets as A

class Game:
    def __init__(self):
        pygame.mixer.pre_init(22050, -16, 2, 512); pygame.init()
        self.sm = SaveManager(); self.has_save = self.sm.exists(); self.save = self.sm.load()
        self.canvas = pygame.Surface((WIDTH, HEIGHT)); self.screen = None
        self.apply_display(); pygame.display.set_caption(TITLE)
        try: pygame.display.set_icon(pygame.image.load(resource_path("assets", "ui", "icon_rod.png")))
        except Exception: pass
        s = self.save["settings"]; self.audio = Audio(s["music"], s["sfx"]); self.audio.start_music()
        from .scene_play import PlayScene
        from ui.hud import HUD
        from ui.main_menu import MainMenu
        from ui.inventory_ui import InventoryUI
        from ui.shop_ui import ShopUI
        from ui.collection_ui import CollectionUI
        from ui.settings_ui import SettingsUI
        from ui.misc_ui import PauseUI, MapUI, ProgressUI, CreditsUI, QuestUI, GuideUI
        from ui.extras_ui import CraftUI, AquariumUI, TourneyUI
        self.PlayScene = PlayScene; self.play = None; self.hud = HUD(self)
        self.screens = {"menu": MainMenu(self), "inventory": InventoryUI(self), "shop": ShopUI(self), "collection": CollectionUI(self),
                        "settings": SettingsUI(self), "pause": PauseUI(self), "map": MapUI(self), "progress": ProgressUI(self), "credits": CreditsUI(self), "quests": QuestUI(self), "guide": GuideUI(self), "craft": CraftUI(self), "aquarium": AquariumUI(self), "tourney": TourneyUI(self)}
        self.stack = []; self.mode = "menu"; self.screens["menu"].on_open()
        self.clock = pygame.time.Clock(); self.running = True; self.autotimer = 0.0

    # ---- display
    def apply_display(self):
        s = self.save["settings"]; w, h = s["size"]
        flags = pygame.FULLSCREEN if s["fullscreen"] else 0
        try: self.screen = pygame.display.set_mode((w, h), flags | (pygame.SCALED if s["fullscreen"] else 0))
        except pygame.error: self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
    def map_mouse(self, pos):
        w, h = self.screen.get_size(); return (int(pos[0] * WIDTH / w), int(pos[1] * HEIGHT / h))

    # ---- flow
    def open(self, name):
        if self.mode == "play" and not self.stack and self.play.fishing.state in (3, 4) and name in ("shop", "map"): return
        self.stack.append(name); self.screens[name].on_open()
    def close(self):
        if self.stack: self.stack.pop()
        if self.stack: self.screens[self.stack[-1]].on_open() if False else None
    def new_game(self):
        self.sm.delete(); keep = self.save["settings"]; self.save = self.sm.load(); self.save["settings"] = keep
        self.start_play()
    def continue_game(self): self.save = self.sm.load(); self.start_play()
    def start_play(self):
        self.has_save = True; self.play = self.PlayScene(self); self.mode = "play"; self.stack.clear(); self.autosave()
    def to_menu(self):
        self.autosave(); self.mode = "menu"; self.stack.clear(); self.screens["menu"].on_open()
    def delete_save(self):
        keep = self.save["settings"]; self.sm.delete(); self.save = self.sm.load(); self.save["settings"] = keep; self.has_save = False
        self.mode = "menu"; self.stack.clear(); self.screens["menu"].on_open()
    def autosave(self):
        if self.mode == "play" or self.has_save: self.sm.save(self.save); self.has_save = True
    def check_achievements(self):
        from .achievements import check
        for n, r in check(self.save): self.hud.toast("Achievement: %s  +%d coins" % (n, r)); self.audio.play("coin")
    def photo(self):
        import os, time
        if self.mode != "play": return
        d = os.path.join(save_dir(), "screenshots"); os.makedirs(d, exist_ok=True)
        surf = pygame.Surface((WIDTH, HEIGHT)); self.play.draw(surf)
        path = os.path.join(d, time.strftime("fishing_tales_%Y%m%d_%H%M%S.png")); pygame.image.save(surf, path)
        self.hud.toast("Photo saved to screenshots folder", (160, 220, 255)); self.audio.play("click")
        if self.stack and self.stack[-1] == "pause": self.stack.clear()
    def quit(self): self.autosave() if self.mode == "play" else None; self.running = False

    # ---- loop
    def run(self):
        while self.running:
            dt = min(0.05, self.clock.tick(FPS) / 1000.0)
            for e in pygame.event.get():
                if e.type == pygame.QUIT: self.quit()
                if e.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN, pygame.MOUSEBUTTONUP):
                    e = pygame.event.Event(e.type, {**e.dict, "pos": self.map_mouse(e.pos)})
                if e.type == pygame.KEYDOWN and e.key == pygame.K_F11:
                    self.save["settings"]["fullscreen"] ^= True; self.apply_display(); continue
                if e.type == pygame.KEYDOWN and e.key == pygame.K_F12: self.photo(); continue
                if e.type == pygame.KEYDOWN and e.key == pygame.K_p and self.mode == "play" and not self.stack: self.open("progress"); continue
                if e.type == pygame.KEYDOWN and e.key in (pygame.K_h, pygame.K_F1) and not self.stack:
                    if self.mode == "play": self.open("guide"); continue
                    elif self.mode == "menu": self.open("guide"); continue
                if self.stack: self.screens[self.stack[-1]].event(e)
                elif self.mode == "menu": self.screens["menu"].event(e)
                elif self.mode == "play": self.play.event(e)
            # update
            if self.mode == "menu": self.screens["menu"].update(dt)
            elif self.mode == "play":
                if not self.stack: self.play.update(dt)
                self.hud.update(dt); self.autotimer += dt
                if self.autotimer > 30: self.autotimer = 0; self.autosave()
            # draw
            c = self.canvas
            if self.mode == "menu": self.screens["menu"].draw(c)
            else: self.play.draw(c); self.hud.draw(c)
            if self.stack:
                top = self.screens[self.stack[-1]]
                if hasattr(top, "update") and self.mode == "play": top.update(dt)
                top.draw(c)
            if self.mode == "menu" and self.stack: pass
            w, h = self.screen.get_size()
            if (w, h) == (WIDTH, HEIGHT): self.screen.blit(c, (0, 0))
            else: self.screen.blit(pygame.transform.scale(c, (w, h)), (0, 0))
            pygame.display.flip()
        self.sm.save(self.save) if self.has_save else None
        pygame.quit()
