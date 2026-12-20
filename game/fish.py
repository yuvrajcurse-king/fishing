"""Fish species database. 18 base sprites + tinted variants give 22 unique species."""
from dataclasses import dataclass
from typing import Optional, Tuple

@dataclass(frozen=True)
class Fish:
    id: str
    name: str
    rarity: str
    price: int
    wmin: float
    wmax: float
    difficulty: float      # 0.1 easy .. 1.0 very hard
    habitat: str
    desc: str
    sprite: str
    tint: Optional[Tuple[int, int, int]] = None
    times: Tuple[str, ...] = ("Morning", "Afternoon", "Evening", "Night")
    xp: int = 10

# habitat names match location ids in locations.py
_F = [
 Fish("minnow","Minnow","Common",8,0.05,0.2,0.10,"Peaceful Lake","A tiny silver swimmer that nibbles at everything.","fish01"),
 Fish("bluegill","Bluegill","Common",14,0.2,0.9,0.15,"Peaceful Lake","A friendly sunfish with a bright blue cheek.","fish04"),
 Fish("carp","Common Carp","Common",20,1.0,6.0,0.25,"Peaceful Lake","A sturdy bottom feeder, loved by beginners.","fish08"),
 Fish("perch","Yellow Perch","Common",18,0.3,1.5,0.2,"Forest River","Striped and cheerful, found near the reeds.","fish05"),
 Fish("goldfish","Pond Goldfish","Uncommon",35,0.2,1.0,0.3,"Peaceful Lake","An escaped pet that found a happy home.","fish03",xp=14),
 Fish("catfish","Catfish","Uncommon",48,2.0,12.0,0.4,"Forest River","Whiskered and stubborn; hides in the dark.","fish07",(150,130,110),("Evening","Night"),16),
 Fish("trout","Rainbow Trout","Uncommon",55,0.8,4.0,0.4,"Forest River","Shimmers like a rainbow in clear water.","fish10",xp=16),
 Fish("bass","Largemouth Bass","Uncommon",60,1.0,7.0,0.45,"Forest River","A fierce fighter with a big appetite.","fish08",(90,170,90),xp=18),
 Fish("golden_carp","Golden Carp","Rare",120,1.5,7.0,0.5,"Peaceful Lake","Its scales glow like coins in the sun.","fish05",(255,215,80),("Morning","Afternoon"),24),
 Fish("salmon","Salmon","Rare",130,2.0,9.0,0.55,"Forest River","Powerful swimmer that leaps upstream.","fish09",(255,140,120),("Morning","Evening"),26),
 Fish("clownfish","Clownfish","Rare",140,0.1,0.4,0.5,"Deep Ocean","Orange and white, wobbling through the reef.","fish10",xp=26),
 Fish("pike","Mountain Pike","Rare",150,3.0,14.0,0.6,"Mountain Lake","Cold-water hunter with razor teeth.","fish07",(120,170,190),xp=28),
 Fish("puffer","Pufferfish","Rare",160,0.5,2.5,0.55,"Deep Ocean","Puffs up when startled. Handle gently.","fish16",xp=28),
 Fish("koi","Red Koi","Epic",260,2.0,10.0,0.65,"Mountain Lake","A graceful symbol of luck.","fish13",xp=40),
 Fish("moon_koi","Moon Koi","Epic",340,2.0,9.0,0.7,"Moonlight Lake","Pale koi that only rises beneath the moon.","fish13",(170,190,255),("Night",),48),
 Fish("zebra","Zebra Angel","Epic",300,0.6,2.0,0.65,"Deep Ocean","Bold stripes flash in the deep blue.","fish12",xp=44),
 Fish("shark","Reef Shark","Epic",420,15.0,60.0,0.8,"Deep Ocean","A sleek ocean predator. Hold on tight!","fish11",xp=60),
 Fish("crystal","Crystal Fish","Legendary",700,0.8,3.0,0.78,"Moonlight Lake","Its body is clear as glass and humming with light.","fish06",(190,255,255),("Evening","Night"),90),
 Fish("eel","Electric Eel","Legendary",780,3.0,20.0,0.8,"Moonlight Lake","Sparks crackle along its long body.","fish14",(255,230,90),("Night",),100),
 Fish("arowana","Golden Arowana","Legendary",1000,4.0,15.0,0.85,"Mountain Lake","A shimmering lucky dragon of the river.","fish18",xp=120),
 Fish("dragon","Legendary Dragon Fish","Mythical",2500,20.0,80.0,0.95,"Deep Ocean","A myth told by old sailors. Few have seen it.","fish15",(255,120,70),("Evening","Night"),300),
]
FISH = {f.id: f for f in _F}
FISH_LIST = list(FISH.values())
assert len(FISH_LIST) >= 20
