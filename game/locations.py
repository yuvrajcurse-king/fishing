"""Fishing locations with fish tables, rarity weights and unlock rules."""
from dataclasses import dataclass, field

@dataclass(frozen=True)
class Location:
    id: str
    name: str
    bg: str                   # background key (day/sunset/night base)
    tint: tuple               # colour overlay to make each place unique
    unlock_level: int
    unlock_cost: int
    rarity_weights: dict
    decor: tuple
    blurb: str

LOCATIONS = [
 Location("lake","Peaceful Lake","bg_day",(0,0,0,0),1,0,
   {"Common":70,"Uncommon":22,"Rare":7,"Epic":1,"Legendary":0.2,"Mythical":0},
   ("tree","flowers","reeds"),"A calm lake with a wooden dock. Perfect for beginners."),
 Location("river","Forest River","bg_day",(20,110,30,80),3,300,
   {"Common":55,"Uncommon":28,"Rare":13,"Epic":3.5,"Legendary":0.5,"Mythical":0},
   ("pine","reeds","rock"),"Fast green water under tall pines."),
 Location("mountain","Mountain Lake","bg_day",(140,180,255,85),6,1200,
   {"Common":40,"Uncommon":30,"Rare":20,"Epic":8,"Legendary":2,"Mythical":0},
   ("pine","rock","pine"),"Cold, clear water high in the hills."),
 Location("moon","Moonlight Lake","bg_night",(0,0,0,0),9,3500,
   {"Common":28,"Uncommon":30,"Rare":24,"Epic":12,"Legendary":5.5,"Mythical":0.5},
   ("cherry","reeds","flowers"),"Glowing water under a silver moon."),
 Location("ocean","Deep Ocean","bg_sunset",(10,40,110,70),12,9000,
   {"Common":22,"Uncommon":28,"Rare":25,"Epic":15,"Legendary":8,"Mythical":2},
   ("rock","reeds"),"Wide open sea. Only a boat can reach the big ones."),
]
LOC = {l.id: l for l in LOCATIONS}
HABITAT_BY_LOC = {l.id: l.name for l in LOCATIONS}
