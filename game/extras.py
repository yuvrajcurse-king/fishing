"""Extra systems: bait crafting, pets, aquarium and fishing tournaments."""
import random

# ---------- crafting
RECIPES = [  # name, need text, rarities, count, coins, bait id, qty
 ("Worm Pack", "2 Common fish", ("Common",), 2, 0, "worm", 3),
 ("Corn Mash", "1 Uncommon fish", ("Uncommon",), 1, 0, "corn", 3),
 ("Shrimp Chum", "1 Rare fish", ("Rare",), 1, 0, "shrimp", 3),
 ("Glow Lure", "1 Epic fish + 100 coins", ("Epic",), 1, 100, "glow", 2),
]
def _matching(save, rarities):
    from .fish import FISH
    idx = [i for i, it in enumerate(save["fish_inv"]) if FISH[it["id"]].rarity in rarities]
    return sorted(idx, key=lambda i: save["fish_inv"][i]["v"])
def can_craft(save, r): return len(_matching(save, r[2])) >= r[3] and save["coins"] >= r[4]
def craft(save, r):
    if not can_craft(save, r): return False
    take = sorted(_matching(save, r[2])[:r[3]], reverse=True)
    for i in take: save["fish_inv"].pop(i)
    save["coins"] -= r[4]; save["baits"][r[5]] = save["baits"].get(r[5], 0) + r[6]; return True

# ---------- pets
PETS = {  # name, price, level, description
 "cat": ("Dock Cat", 400, 3, "Bites come 12% faster."),
 "duck": ("Lucky Duck", 900, 5, "Fish sell for 10% more."),
 "frog": ("Reel Frog", 1600, 7, "Reel zone is 10% wider."),
}
def pet_mult(save, kind):
    return {"cat": 1.12, "duck": 1.10, "frog": 1.10}[kind] if save.get("pet") == kind else 1.0

# ---------- aquarium
AQ_CAP = [4, 8, 12, 20]; AQ_COST = [600, 2000, 6000]
def aq_cap(save): return AQ_CAP[min(save["aquarium"]["lvl"], len(AQ_CAP) - 1)]
def aq_update(save, dt):
    a = save["aquarium"]
    if a["fish"]:
        a["stash"] = min(300 * (a["lvl"] + 1), a["stash"] + sum(f["v"] for f in a["fish"]) * 0.05 / 60 * dt)
def aq_add(save, i):
    a = save["aquarium"]
    if 0 <= i < len(save["fish_inv"]) and len(a["fish"]) < aq_cap(save): a["fish"].append(save["fish_inv"].pop(i)); return True
    return False
def aq_remove(save, i):
    from .economy import capacity
    a = save["aquarium"]
    if 0 <= i < len(a["fish"]) and len(save["fish_inv"]) < capacity(save): save["fish_inv"].append(a["fish"].pop(i)); return True
    return False
def aq_collect(save):
    from . import inventory
    c = int(save["aquarium"]["stash"]); save["aquarium"]["stash"] -= c
    if c: inventory.gain(save, c)
    return c

# ---------- tournament
T_LEN = 180.0; T_FEE = 50; RIVALS = ["Old Pete", "Marina", "Captain Finn"]
def tourney_start(save):
    if save["coins"] < T_FEE or save.get("tourney"): return False
    save["coins"] -= T_FEE; base = 90 + 45 * save["level"]
    save["tourney"] = {"t": T_LEN, "score": 0, "rivals": [(n, int(base * random.uniform(0.55, 1.35))) for n in RIVALS]}
    return True
def standings(tr):
    el = 1 - tr["t"] / T_LEN; rows = [("You", tr["score"], True)]
    for n, fin in tr["rivals"]: rows.append((n, int(fin * el ** 0.9), False))
    return sorted(rows, key=lambda r: -r[1])
def tourney_finish(save):
    tr = save["tourney"]; save["tourney"] = None
    final = [("You", tr["score"], True)] + [(n, f, False) for n, f in tr["rivals"]]; final.sort(key=lambda r: -r[1])
    rank = [r[2] for r in final].index(True) + 1; prize = {1: 300 + 40 * save["level"], 2: 150 + 20 * save["level"], 3: 75}.get(rank, 0)
    if prize:
        from . import inventory; inventory.gain(save, prize)
    if rank == 1: save["stats"]["tourney_wins"] = save["stats"].get("tourney_wins", 0) + 1
    return {"rank": rank, "prize": prize, "rows": final}
