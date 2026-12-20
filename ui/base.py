import pygame
from .widgets import panel, Button, dim
from game import assets as A

class Screen:
    """Overlay/full screen with a list of buttons."""
    title = ""
    def __init__(self, game): self.g = game; self.buttons = []
    def on_open(self): pass
    def event(self, e):
        for b in list(self.buttons): b.event(e, self.g.audio)
        if e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE: self.g.close()
    def update(self, dt): pass
    def draw_dim(self, surf): dim(surf)
    def draw(self, surf):
        for b in self.buttons: b.draw(surf)
