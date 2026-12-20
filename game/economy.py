"""Shop catalog, pricing and XP/level formulas."""
RODS = {  # id: name, price, level, cast_power, bite_speed, control(wider catch zone), strength(less escape), desc
 "twig":   ("Twig Rod",       0,    1, 1.0, 1.0, 1.0, 1.0, "A simple starter rod."),
 "bamboo": ("Bamboo Rod",     150,  2, 1.1, 1.15, 1.15, 1.1, "Lighter and bites come faster."),
 "advanced":("Advanced Rod",  750,  4, 1.2, 1.3, 1.3, 1.25, "+50% catch rate feel: wider reel zone."),
 "carbon": ("Carbon Rod",     2400, 8, 1.3, 1.5, 1.5, 1.5, "Pro rod. Strong and responsive."),
 "master": ("Master Rod",     8000, 12, 1.5, 1.8, 1.8, 2.0, "The finest rod ever crafted."),
}
BAITS = {  # id: name, price per pack(5), luck (rarity boost), bite_speed, desc
 "worm":   ("Worm",        10, 0.0, 1.0, "Cheap and reliable."),
 "corn":   ("Sweet Corn",  25, 0.15, 1.2, "Faster bites."),
 "shrimp": ("Shrimp",      60, 0.35, 1.3, "Attracts better fish."),
 "glow":   ("Glow Lure",  150, 0.7, 1.5, "Rare fish love it."),
}
EQUIPMENT = {
 "lantern": ("Lantern", 400, 5, "Night fish bite 25% faster."),
 "net":     ("Landing Net", 600, 5, "Fish escape less often."),
 "sunhat":  ("Lucky Hat", 1500, 7, "+10% rarity luck."),
}
BOATS = [("No boat",0,1),("Rowboat",1500,5),("Fishing Skiff",6000,10)]  # name, price, level
STORAGE = [(10,0),(20,200),(35,800),(60,2500),(100,7000)]               # capacity, price

def xp_needed(level): return 60 + 40 * (level - 1) + 10 * (level - 1) ** 2
def capacity(save): return STORAGE[min(save["storage_lvl"], len(STORAGE) - 1)][0]
def rod_stats(save): return RODS[save["rod"]]
