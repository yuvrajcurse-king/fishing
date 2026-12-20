import os, sys, random
os.environ["SDL_VIDEODRIVER"]="dummy"; os.environ["SDL_AUDIODRIVER"]="dummy"; os.environ["APPDATA"]="/tmp/ft_x"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pygame, glob
from game.game_manager import Game
from game import extras as X, inventory as inv
from game.fishing import *
g = Game(); g.new_game(); sv = g.save; random.seed(3)
def shot(n):
    g.canvas.fill((0,0,0)); g.play.draw(g.canvas); g.hud.draw(g.canvas)
    if g.stack: g.screens[g.stack[-1]].draw(g.canvas)
    pygame.image.save(g.canvas, f"/tmp/shots/x_{n}.png")
# crafting
for _ in range(4): inv.add_fish(sv, "minnow", 0.1)
inv.add_fish(sv, "goldfish", 0.5)
r = X.RECIPES[0]; assert X.craft(sv, r) and sv["baits"]["worm"] == 8 and len(sv["fish_inv"]) == 3
assert X.craft(sv, X.RECIPES[1]) and sv["baits"]["corn"] == 3
assert not X.craft(sv, X.RECIPES[2])
# aquarium
for f in ("carp", "bluegill", "bass", "koi", "salmon"): inv.add_fish(sv, f, 2.0)
n0 = len(sv["fish_inv"])
for _ in range(5): X.aq_add(sv, 0)
assert len(sv["aquarium"]["fish"]) == 4 and len(sv["fish_inv"]) == n0 - 4      # capacity 4
X.aq_update(sv, 600); c = X.aq_collect(sv); print("aquarium income after 10min:", c); assert c > 0
assert X.aq_remove(sv, 0)
g.check_achievements()
# pets perks
sv["pet"] = "duck"; inv.add_fish(sv, "carp", 3.0); v = sv["fish_inv"][-1]["v"]; assert inv.sell_index(sv, len(sv["fish_inv"]) - 1) == int(v * 1.1)
sv["pet"] = "cat"; assert abs(g.play.fishing.bite_speed() / (1.0 * 0.7 * 1.0) - 1.12) < 0.5
# shop pets
g.open("shop"); sh = g.screens["shop"]; sv["coins"] = 5000; sv["level"] = 4; sh.buy_pet("cat"); assert sv["pet"] == "cat" and "cat" in sv["pets"]
sh.buy_pet("frog"); assert "frog" not in sv["pets"]     # level gate
g.stack.clear()
# tournament
sv["coins"] = 100; assert X.tourney_start(sv) and sv["coins"] == 50 and not X.tourney_start(sv)
g.play.update(1/60); sv["tourney"]["score"] = 10**6; sv["tourney"]["t"] = 0.01
shot("tourney_hud"); g.play.update(0.1)
from ui.extras_ui import TourneyUI
print("tourney result:", TourneyUI.result["rank"], TourneyUI.result["prize"], "stack", g.stack); assert g.stack[-1] == "tourney" and sv["tourney"] is None
shot("tourney_result"); TourneyUI.result = None; g.stack.clear()
# photo
g.photo(); print("photos:", glob.glob("/tmp/ft_x/FishingTales/screenshots/*.png"))
# screens render
for name in ("craft", "aquarium", "tourney", "pause", "inventory"):
    g.stack.clear(); g.open(name)
    if name == "inventory": g.screens[name].tab = 4
    shot(name)
g.stack.clear(); g.autosave(); g2 = g.sm.load(); assert g2["aquarium"]["fish"] == sv["aquarium"]["fish"] and g2["pets"] == sv["pets"]
print("EXTRAS OK")
