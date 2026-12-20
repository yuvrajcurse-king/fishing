"""Procedural pixel-art pets (no sprite sheet art exists for them)."""
import math, pygame
_PAL = {"o": (235, 150, 60), "d": (120, 70, 30), "w": (255, 255, 255), "k": (30, 25, 25), "p": (255, 150, 160),
        "y": (255, 220, 70), "b": (255, 140, 30), "g": (90, 190, 80), "G": (50, 130, 50), "r": (230, 80, 80)}
ART = {
 "cat": ["..d....d....", ".dod..dod...", ".dooddoood..", ".dwkooowkd..", ".dooopoood..", "..dooooood..", "..dooooood.d", ".dooooooood.", ".dooooooood.", ".dododdodod.", "..dd.dd.dd.."],
 "duck": ["....yyy.....", "...yyyyy....", "...ykyyybb..", "...yyyyybb..", "....yyyy....", "..yyyyyyy...", ".yyyyyyyyy..", ".yyywyyyyy..", ".yyyyyyyyy..", "..yyyyyyy...", "...b..b....."],
 "frog": ["..wk..wk....", ".gwkggwkg...", ".ggggggggg..", ".gggggggGg..", "..rrrrrrr...", "..ggggggg...", ".gggggggggg.", "gGgggggggGg.", "gGggggggggG.", "GG.GG..GG.GG", "............"],
}
_cache = {}
def sprite(kind, scale=5):
    k = (kind, scale)
    if k not in _cache:
        rows = ART[kind]; s = pygame.Surface((len(rows[0]) * scale, len(rows) * scale), pygame.SRCALPHA)
        for y, row in enumerate(rows):
            for x, c in enumerate(row):
                if c in _PAL: pygame.draw.rect(s, _PAL[c], (x * scale, y * scale, scale, scale))
        _cache[k] = s
    return _cache[k]
def draw(surf, kind, pos, t):
    s = sprite(kind); hop = abs(math.sin(t * 2.2)) * 4 if int(t / 3) % 4 == 0 else 0
    surf.blit(s, s.get_rect(midbottom=(pos[0], pos[1] - int(hop))))
