"""Inventory logic: fish storage, baits, selling."""
import random
from .fish import FISH
from .economy import capacity, xp_needed

def add_fish(save, fid, weight, perfect=False):
    if len(save["fish_inv"]) >= capacity(save): return False
    f = FISH[fid]
    value = int(f.price * (0.7 + 0.6 * (weight - f.wmin) / max(0.01, f.wmax - f.wmin)) * (1.25 if perfect else 1))
    save["fish_inv"].append({"id": fid, "w": round(weight, 2), "v": value})
    c = save["collection"].setdefault(fid, {"count": 0, "best": 0.0})
    c["count"] += 1; c["best"] = max(c["best"], round(weight, 2))
    st = save["stats"]; st["caught"] += 1
    if weight > st["largest"]: st["largest"] = round(weight, 2); st["largest_name"] = f.name
    if perfect: st["perfect"] += 1
    return True

def _pm(save):
    from .extras import pet_mult
    return pet_mult(save, "duck")

def sell_index(save, i):
    if 0 <= i < len(save["fish_inv"]):
        item = save["fish_inv"].pop(i); v = int(item["v"] * _pm(save)); gain(save, v); return v
    return 0

def sell_all(save):
    total = int(sum(x["v"] for x in save["fish_inv"]) * _pm(save)); save["fish_inv"].clear(); gain(save, total); return total

def gain(save, coins):
    from . import quests
    save["coins"] += coins; save["stats"]["coins_earned"] += coins
    save.setdefault("pending_quest", []).extend(quests.event(save, "earn", coins))

def add_xp(save, amount):
    """Returns number of levels gained."""
    save["xp"] += amount; ups = 0
    while save["xp"] >= xp_needed(save["level"]):
        save["xp"] -= xp_needed(save["level"]); save["level"] += 1; ups += 1
    return ups

def use_bait(save):
    b = save["bait"]
    if b == "none": return
    if save["baits"].get(b, 0) > 0:
        save["baits"][b] -= 1
        if save["baits"][b] <= 0: save["bait"] = "none"
    else: save["bait"] = "none"
