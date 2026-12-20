"""Slice the Fishing Tales asset sheet into individual transparent PNGs."""
import os, sys
from collections import deque
from PIL import Image
SHEET = sys.argv[1] if len(sys.argv) > 1 else "49450.png"
OUT = os.path.join(os.path.dirname(__file__), "..", "assets")
im = Image.open(SHEET).convert("RGBA")
print("corner px", im.getpixel((2,2)), im.getpixel((760,5)))

def is_bg(p, tol=26):
    return p[0] > 255-tol and p[1] > 255-tol and p[2] > 255-tol

def cut(box, name, folder, keep_bg=False, trim=True):
    c = im.crop(box).copy()
    if not keep_bg:
        w, h = c.size; px = c.load(); seen = bytearray(w*h); dq = deque()
        for x in range(w):
            for y in (0, h-1): dq.append((x,y))
        for y in range(h):
            for x in (0, w-1): dq.append((x,y))
        while dq:
            x, y = dq.popleft()
            if x<0 or y<0 or x>=w or y>=h or seen[y*w+x]: continue
            seen[y*w+x] = 1
            if is_bg(px[x,y]):
                px[x,y] = (0,0,0,0)
                dq.extend(((x+1,y),(x-1,y),(x,y+1),(x,y-1)))
        if trim:
            bb = c.getbbox()
            if bb: c = c.crop(bb)
    d = os.path.join(OUT, folder); os.makedirs(d, exist_ok=True)
    c.save(os.path.join(d, name + ".png"))

S = [
 ("logo",(10,10,455,275),"ui"),
 ("p_idle",(470,60,540,200),"sprites"),("p_walk",(555,60,625,200),"sprites"),
 ("p_run",(645,60,725,200),"sprites"),("p_cast",(735,30,830,200),"sprites"),
 ("p_reel",(830,30,950,200),"sprites"),("p_celebrate",(960,50,1070,200),"sprites"),
 # fish 20 sprites
 ("fish01",(1085,60,1155,100),"sprites"),("fish02",(1160,55,1235,100),"sprites"),
 ("fish03",(1240,45,1315,105),"sprites"),("fish04",(1320,45,1405,100),"sprites"),
 ("fish05",(1420,45,1520,105),"sprites"),("fish06",(1085,110,1160,160),"sprites"),
 ("fish07",(1170,110,1240,160),"sprites"),("fish08",(1250,105,1340,155),"sprites"),
 ("fish09",(1350,110,1435,160),"sprites"),("fish10",(1440,105,1520,155),"sprites"),
 ("fish11",(1082,160,1195,220),"sprites"),("fish12",(1200,160,1265,215),"sprites"),
 ("fish13",(1275,160,1370,215),"sprites"),("fish14",(1375,155,1485,200),"sprites"),
 ("fish15",(1085,225,1180,270),"sprites"),("fish16",(1190,225,1270,275),"sprites"),
 ("fish17",(1265,215,1385,265),"sprites"),("fish18",(1390,195,1520,270),"sprites"),
 ("icon_coin",(515,320,570,375),"ui"),("icon_gem",(583,320,642,375),"ui"),
 ("icon_star",(655,320,710,370),"ui"),("icon_heart",(725,320,780,370),"ui"),
 ("icon_bolt",(798,315,845,370),"ui"),("icon_rod",(515,385,580,460),"ui"),
 ("icon_hook",(595,385,645,455),"ui"),("icon_worm",(660,390,715,450),"ui"),
 ("icon_bucket",(730,385,780,455),"ui"),("icon_chest",(795,385,860,455),"ui"),
 ("icon_gear",(518,475,580,535),"ui"),("icon_shop",(590,475,655,535),"ui"),
 ("icon_trophy",(665,475,725,535),"ui"),("icon_map",(735,475,795,530),"ui"),
 ("icon_book",(805,475,865,535),"ui"),
 ("tile_grass",(18,320,90,390),"tiles"),("tile_dirt",(97,320,168,390),"tiles"),
 ("tile_sand",(177,320,244,390),"tiles"),("tile_water",(253,320,322,390),"tiles"),
 ("tile_stone",(330,320,400,390),"tiles"),("tile_wood",(408,320,480,390),"tiles"),
 ("tree",(15,410,105,530),"tiles"),("pine",(112,405,180,530),"tiles"),
 ("cherry",(185,410,270,530),"tiles"),("rock",(278,435,360,510),"tiles"),
 ("flowers",(365,425,415,530),"tiles"),("reeds",(420,430,485,525),"tiles"),
 ("bg_sunset",(20,587,210,772),"backgrounds"),("bg_day",(219,587,418,772),"backgrounds"),
 ("bg_night",(427,587,620,772),"backgrounds"),
 ("fx_splash",(650,610,720,665),"sprites"),("fx_bubbles",(740,610,780,670),"sprites"),
 ("bobber",(785,605,865,660),"sprites"),("fx_fishjump",(885,600,945,705),"sprites"),
 ("fx_glow",(640,695,740,785),"sprites"),("fx_sparkle",(740,680,830,725),"sprites"),
 ("fx_splash2",(740,730,850,795),"sprites"),
 ("btn_play",(889,322,1038,362),"ui"),("btn_shop",(889,368,1038,408),"ui"),
 ("btn_inventory",(889,414,1038,454),"ui"),("btn_settings",(889,460,1038,498),"ui"),
 ("btn_quit",(889,505,1038,543),"ui"),("btn_buy",(1060,325,1180,362),"ui"),
 ("btn_upgrade",(1060,370,1182,410),"ui"),("btn_sell",(1060,415,1182,453),"ui"),
 ("btn_back",(1060,462,1182,500),"ui"),("btn_next",(1060,505,1182,543),"ui"),
 ("prop_house",(20,840,125,985),"sprites"),("prop_stall",(145,835,250,950),"sprites"),
 ("prop_boat",(260,835,375,925),"sprites"),("prop_sign",(383,835,425,915),"sprites"),
 ("prop_fire",(440,850,490,915),"sprites"),("prop_lantern",(510,840,550,915),"sprites"),
 ("prop_barrel1",(130,935,190,1000),"sprites"),("prop_barrel2",(205,935,265,995),"sprites"),
 ("prop_crate",(268,940,320,995),"sprites"),("prop_net",(395,935,455,1000),"sprites"),
 ("prop_chest",(485,935,555,995),"sprites"),
]
for n, b, f in S: cut(b, n, f)
# cut the fish sprites that need a 'keep box' (glow) separately
cut((1218,322,1520,466),"panel_catch","ui",keep_bg=True)
cut((1218,486,1520,620),"panel_shop","ui",keep_bg=True)
cut((1240,668,1515,788),"panel_inv","ui",keep_bg=True)
cut((980,620,1205,658),"bar_tension","ui",keep_bg=True)
cut((980,677,1212,722),"bar_reel","ui",keep_bg=True)
cut((1000,740,1210,790),"perfect","ui")
print("done")
