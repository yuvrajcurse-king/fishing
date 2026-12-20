import os, sys, time, random
os.environ["SDL_VIDEODRIVER"]="dummy"; os.environ["SDL_AUDIODRIVER"]="dummy"; os.environ["APPDATA"]="/tmp/ft_appdata2"
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pygame
from game.game_manager import Game
from game import inventory as inv
from game.fish import FISH_LIST, FISH
from game.fishing import *
g = Game(); g.new_game(); sv = g.save
# every fish can be picked & added; weights respected
for loc in ("lake","river","mountain","moon","ocean"):
    sv["location"]=loc; picks={g.play.fishing.pick_fish().id for _ in range(400)}; print(loc, len(picks), "species")
for f in FISH_LIST: assert inv.add_fish(sv, f.id, (f.wmin+f.wmax)/2) or len(sv["fish_inv"])>=10, f.id
sv["fish_inv"].clear()
# capacity
for i in range(12): inv.add_fish(sv,"minnow",0.1)
assert len(sv["fish_inv"])==10
# selling
c=sv["coins"]; v=inv.sell_all(sv); assert sv["coins"]==c+v and not sv["fish_inv"]
# shop restrictions
g.open("shop"); sh=g.screens["shop"]; sv["coins"]=100; sv["level"]=1
sh.buy_rod("master"); assert "master" not in sv["owned_rods"]
sv["coins"]=1000; sv["level"]=5; sh.buy_rod("advanced"); assert sv["rod"]=="advanced" and sv["coins"]==250
sh.buy_boat(2); assert sv["boat"]==0
sh.buy_storage(1); assert sv["storage_lvl"]==1 and sv["coins"]==50
sh.tab=1; sh.buy_bait("worm"); assert sv["baits"]["worm"]==10
g.stack.clear()
# map unlocking
g.open("map"); mp=g.screens["map"]; from game.locations import LOC
sv["level"]=3; sv["coins"]=400; mp.travel(LOC["river"]); assert "river" in sv["unlocked"] and sv["location"]=="river"
g.stack.clear(); mp.travel(LOC["ocean"]); assert "ocean" not in sv["unlocked"]
# achievements + xp
from game.achievements import check; inv.add_fish(sv,"golden_carp",3.0); print("ach", check(sv))
# many catches via minigame sim, count outcomes
sv["location"]="lake"; fs=g.play.fishing; res=[0,0]
random.seed(2)
for _ in range(60):
    fs.state=IDLE; fs.press(); 
    for _ in range(3000):
        fs.update(1/60,False)
        if fs.state==BITE: break
    fs.press()
    n=0
    while fs.state==REEL and n<9000:
        fs.update(1/60, fs.zone+fs.zone_w/2 < fs.fpos + random.uniform(-110,110)); n+=1
    res[fs.caught]+=1; sv["fish_inv"].clear()
print("sim catch/escape (bad-ish player):", res[1], res[0])
# save round-trip
g.autosave(); g2=g.sm.load(); assert g2["coins"]==sv["coins"] and g2["collection"]==sv["collection"]
# perf
g.mode="play"; t=time.time()
for i in range(120): g.play.update(1/60); g.play.draw(g.canvas); g.hud.draw(g.canvas)
print("ms/frame (software, headless):", round((time.time()-t)/120*1000,2))
print("ALL OK")
