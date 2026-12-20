import os, sys, random
os.environ["SDL_VIDEODRIVER"] = "dummy"; os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["APPDATA"] = "/tmp/ft_appdata"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pygame
from game.game_manager import Game
from game.fishing import *
g = Game(); out = "/tmp/shots"; os.makedirs(out, exist_ok=True)
def frame(n=1, dt=1/60):
    for _ in range(n):
        if g.mode == "menu": g.screens["menu"].update(dt)
        else:
            if not g.stack: g.play.update(dt)
            g.hud.update(dt)
    c = g.canvas
    if g.mode == "menu": g.screens["menu"].draw(c)
    else: g.play.draw(c); g.hud.draw(c)
    if g.stack: g.screens[g.stack[-1]].draw(c)
def shot(name): frame(1); pygame.image.save(g.canvas, f"{out}/{name}.png")
def key(k): 
    ev = pygame.event.Event(pygame.KEYDOWN, key=k)
    (g.screens[g.stack[-1]] if g.stack else g.play).event(ev)
shot("menu"); g.new_game(); random.seed(1)
shot("idle"); key(pygame.K_SPACE); frame(20); shot("cast")
fs = g.play.fishing
for _ in range(2000):
    frame(1)
    if fs.state == BITE: break
shot("bite"); key(pygame.K_SPACE)
assert fs.state == REEL, fs.state
shot("reel0")
# auto-play reel: hold space when zone left of fish
n = 0
while fs.state == REEL and n < 6000:
    holding = fs.zone + fs.zone_w / 2 < fs.fpos
    g.play.fishing.update(1/60, holding); n += 1
    if n == 120: shot("reel1")
print("state", fs.state, "caught", fs.caught, fs.msg)
shot("result")
key(pygame.K_SPACE) if False else None
for name in ("inventory", "shop", "collection", "map", "progress", "settings", "pause", "credits"):
    g.stack.clear(); g.open(name); shot(name)
g.stack.clear()
# time/weather variants
for t, w in ((0.3, "Sunny"), (0.5, "Cloudy"), (0.76, "Rainy"), (0.95, "Foggy")):
    g.play.world.t = t; g.play.world.weather = w; g.play.fishing.state = IDLE; shot(f"tw_{t}_{w}")
for loc in ("river", "mountain", "moon", "ocean"):
    g.save["location"] = loc; g.play.world.t = 0.4; g.play.world.weather = "Sunny"; shot("loc_" + loc)
# save round trip + corruption
g.autosave(); p = g.sm.path; open(p, "w").write("{broken")
d = g.sm.load(); print("corrupt recovered:", d["coins"] is not None)
print("ok")
