import pygame
from game import assets as A
from .base import Screen
from .widgets import Button, Slider, panel, INK

SIZES = [(960, 540), (1280, 720), (1600, 900), (1920, 1080)]

class SettingsUI(Screen):
    def on_open(self):
        s = self.g.save["settings"]; self.confirm = False
        self.music = Slider((420, 160, 380, 16), s["music"], self.set_music)
        self.sfx = Slider((420, 220, 380, 16), s["sfx"], self.set_sfx)
        self.b_full = Button((420, 270, 220, 46), "", self.toggle_full, size=22)
        self.b_res = Button((420, 328, 220, 46), "", self.cycle_res, size=22)
        self.b_anim = Button((420, 386, 220, 46), "", self.toggle_anim, size=22)
        self.b_del = Button((420, 444, 220, 46), "Delete Save", lambda: setattr(self, "confirm", True), size=22, color=(190, 80, 60))
        self.yes = Button((460, 410, 110, 46), "Delete", self.do_delete, color=(190, 80, 60)); self.no = Button((590, 410, 110, 46), "Cancel", lambda: setattr(self, "confirm", False))
        self.back = Button((960, 560, 160, 50), "Back", self.g.close)
    def set_music(self, v): self.g.save["settings"]["music"] = v; self.g.audio.music_vol = v; self.g.audio.apply()
    def set_sfx(self, v): self.g.save["settings"]["sfx"] = v; self.g.audio.sfx_vol = v; self.g.audio.apply()
    def toggle_full(self): self.g.save["settings"]["fullscreen"] ^= True; self.g.apply_display()
    def cycle_res(self):
        s = self.g.save["settings"]; cur = tuple(s["size"]); i = SIZES.index(cur) if cur in SIZES else 1
        s["size"] = list(SIZES[(i + 1) % len(SIZES)]); self.g.apply_display()
    def toggle_anim(self): self.g.save["settings"]["animations"] ^= True
    def do_delete(self): self.confirm = False; self.g.delete_save()
    def event(self, e):
        if self.confirm: self.yes.event(e, self.g.audio); self.no.event(e, self.g.audio); return
        self.music.event(e); self.sfx.event(e)
        for b in (self.b_full, self.b_res, self.b_anim, self.b_del, self.back): b.event(e, self.g.audio)
        if e.type == pygame.MOUSEBUTTONUP: self.g.autosave()
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: self.g.close()
    def draw(self, surf):
        self.draw_dim(surf); s = self.g.save["settings"]
        panel(surf, (140, 90, 1000, 540), "Settings")
        A.text(surf, "Music", 24, (180, 152), color=INK, shadow=False); self.music.draw(surf)
        A.text(surf, "Effects", 24, (180, 212), color=INK, shadow=False); self.sfx.draw(surf)
        A.text(surf, "Display", 24, (180, 278), color=INK, shadow=False); self.b_full.label = "Fullscreen" if s["fullscreen"] else "Windowed"
        A.text(surf, "Resolution", 24, (180, 336), color=INK, shadow=False); self.b_res.label = "%dx%d" % tuple(s["size"])
        A.text(surf, "Animations", 24, (180, 394), color=INK, shadow=False); self.b_anim.label = "On" if s["animations"] else "Off"
        A.text(surf, "Save data", 24, (180, 452), color=INK, shadow=False)
        for b in (self.b_full, self.b_res, self.b_anim, self.b_del): b.draw(surf)
        A.text(surf, "Controls", 24, (700, 270), color=INK, shadow=False)
        for i, t in enumerate(["SPACE  Cast / Hook / Reel (hold)", "I  Inventory      S  Shop", "C  Fish Collection  M  Map  Q  Quests", "B  Change bait     P  Progress", "ESC  Pause / Back", "Mouse  Click buttons"]):
            A.text(surf, t, 19, (700, 310 + i * 30), color=INK, shadow=False, bold=False)
        self.back.draw(surf)
        if self.confirm:
            self.draw_dim(surf); panel(surf, (400, 300, 480, 180), "Delete Save")
            A.text(surf, "This permanently erases your progress.", 22, (640, 370), anchor="center", color=INK, shadow=False)
            self.yes.draw(surf); self.no.draw(surf)
