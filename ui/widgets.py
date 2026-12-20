"""Reusable UI widgets drawn in one cohesive wood / parchment / glass style."""
import pygame
from game import assets as A

# ---- palette -------------------------------------------------------------
WOOD = (205, 124, 52); WOOD_D = (116, 64, 28); WOOD_L = (244, 178, 96)
PARCH = (248, 232, 194); PARCH_D = (205, 168, 112); INK = (84, 48, 26)
INK_SOFT = (128, 92, 58); FRAME = (58, 33, 18)
GOLD = (255, 214, 90); GOOD = (96, 190, 84); BAD = (200, 72, 52)
GREEN = (92, 168, 70); RED = (196, 78, 58)

_cache = {}
def _cached(key, fn):
    if key not in _cache: _cache[key] = fn()
    return _cache[key]

def _shade(c, k): return tuple(max(0, min(255, int(v * k))) for v in c[:3])
def _lift(c, n): return tuple(max(0, min(255, v + n)) for v in c[:3])

def _vgrad(size, top, bottom, radius=0, alpha=255):
    w, h = size; s = pygame.Surface(size, pygame.SRCALPHA)
    for y in range(h):
        t = y / max(1, h - 1)
        pygame.draw.line(s, tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3)) + (alpha,), (0, y), (w, y))
    if radius:
        m = pygame.Surface(size, pygame.SRCALPHA); pygame.draw.rect(m, (255, 255, 255, 255), m.get_rect(), border_radius=radius)
        s.blit(m, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return s

def _blend_rect(dst, color, rect, radius=0, width=0):
    """Draw a translucent rounded rect with real alpha blending."""
    rect = pygame.Rect(rect); t = pygame.Surface(rect.size, pygame.SRCALPHA)
    pygame.draw.rect(t, color, t.get_rect(), width, border_radius=radius); dst.blit(t, rect.topleft)

# ---- panels --------------------------------------------------------------
def _panel_surface(w, h, alpha):
    pad = 16; s = pygame.Surface((w + pad * 2, h + pad * 2 + 8), pygame.SRCALPHA)
    for g in range(10, 0, -1):                                   # soft drop shadow
        pygame.draw.rect(s, (0, 0, 0, int(60 * (1 - g / 11))), (pad - g, pad - g + 8, w + 2 * g, h + 2 * g), border_radius=20 + g)
    o = pygame.Rect(pad, pad, w, h)
    pygame.draw.rect(s, FRAME, o, border_radius=18)
    wood = o.inflate(-6, -6); s.blit(_vgrad(wood.size, (196, 118, 54), (124, 70, 32), 15), wood.topleft)
    _blend_rect(s, (255, 214, 150, 90), wood.inflate(-6, -6), 13, 2)
    pr = o.inflate(-26, -26)
    pygame.draw.rect(s, (88, 50, 24), pr.inflate(4, 4), border_radius=11)
    s.blit(_vgrad(pr.size, (253, 242, 210), (240, 217, 168), 9, alpha), pr.topleft)
    _blend_rect(s, (205, 165, 105, 150), pr.inflate(-14, -14), 7, 2)
    for cx, cy in ((o.left + 12, o.top + 12), (o.right - 12, o.top + 12), (o.left + 12, o.bottom - 12), (o.right - 12, o.bottom - 12)):
        pygame.draw.circle(s, (88, 50, 24), (cx, cy), 6); pygame.draw.circle(s, (240, 200, 125), (cx, cy), 4); pygame.draw.circle(s, (255, 240, 200), (cx - 1, cy - 1), 1)
    return s, pad

def _title_surface(title):
    f = A.font(28); w = max(230, f.size(title)[0] + 100); h = 50
    s = pygame.Surface((w + 8, h + 12), pygame.SRCALPHA)
    _blend_rect(s, (0, 0, 0, 90), (4, 8, w, h), 14)
    pygame.draw.rect(s, FRAME, (4, 2, w, h), border_radius=14)
    s.blit(_vgrad((w - 6, h - 6), (238, 156, 72), (172, 96, 40), 11), (7, 5))
    _blend_rect(s, (255, 230, 170, 110), (11, 8, w - 14, 3), 2)
    for x in (22, w - 10):
        pygame.draw.circle(s, (88, 50, 24), (x, 2 + h // 2), 5); pygame.draw.circle(s, (240, 200, 125), (x, 2 + h // 2), 3)
    return s

def panel(surf, rect, title=None, alpha=245):
    rect = pygame.Rect(rect)
    s, pad = _cached(("panel", rect.w, rect.h, alpha), lambda: _panel_surface(rect.w, rect.h, alpha))
    surf.blit(s, (rect.x - pad, rect.y - pad))
    if title:
        ts = _cached(("title", title), lambda: _title_surface(title))
        r = ts.get_rect(midtop=(rect.centerx, rect.top - 28)); surf.blit(ts, r)
        A.text(surf, title, 28, (r.centerx, r.top + 27), anchor="center")

def card(surf, rect, selected=False, accent=None, radius=10):
    """Cream inset card used for list rows and description panes."""
    rect = pygame.Rect(rect)
    def mk():
        return _vgrad(rect.size, (255, 248, 226), (246, 230, 190), radius)
    surf.blit(_cached(("card", rect.size, radius), mk), rect)
    border = (240, 170, 50) if selected else (accent or PARCH_D)
    pygame.draw.rect(surf, border, rect, 4 if selected else 3, border_radius=radius)
    if selected: _blend_rect(surf, (255, 210, 90, 60), rect.inflate(-6, -6), radius - 2, 3)

def glass(surf, rect, alpha=190, radius=14, tint=(30, 22, 24), border=(255, 220, 150)):
    """Dark translucent HUD plate with a thin warm border and soft top sheen."""
    rect = pygame.Rect(rect)
    def mk():
        s = pygame.Surface(rect.size, pygame.SRCALPHA)
        pygame.draw.rect(s, tint + (alpha,), s.get_rect(), border_radius=radius)
        _blend_rect(s, (255, 255, 255, 20), (4, 4, rect.w - 8, max(4, rect.h // 2 - 4)), max(2, radius - 4))
        pygame.draw.rect(s, border + (120,), s.get_rect(), 2, border_radius=radius)
        return s
    surf.blit(_cached(("glass", rect.size, alpha, radius, tint, border), mk), rect)

def slot(surf, rect, border=None, selected=False, radius=10):
    """Dark inset item slot (inventory / bag / collection)."""
    rect = pygame.Rect(rect)
    def mk():
        s = _vgrad(rect.size, (92, 68, 52), (62, 44, 36), radius)
        _blend_rect(s, (0, 0, 0, 70), (0, 0, rect.w, 6), radius)
        return s
    surf.blit(_cached(("slot", rect.size, radius), mk), rect)
    pygame.draw.rect(surf, border or (38, 24, 16), rect, 3, border_radius=radius)
    if selected:
        pygame.draw.rect(surf, (255, 226, 120), rect.inflate(6, 6), 3, border_radius=radius + 2)
        _blend_rect(surf, (255, 226, 120, 50), rect, radius)

def dim(surf):
    def mk():
        s = pygame.Surface((1280, 720), pygame.SRCALPHA); s.fill((8, 14, 30, 150))
        for i in range(70):
            pygame.draw.rect(s, (4, 8, 20, 150 + int(70 * (1 - i / 70) ** 2)), (i, i, 1280 - 2 * i, 720 - 2 * i), 1)
        return s
    surf.blit(_cached(("dim",), mk), (0, 0))

# ---- small pieces --------------------------------------------------------
def keycap(surf, key, pos, size=15, anchor="midleft"):
    f = A.font(size); w = max(26, f.size(key)[0] + 14); h = size + 10
    r = pygame.Rect(0, 0, w, h); setattr(r, anchor, pos)
    pygame.draw.rect(surf, (60, 36, 20), r.move(0, 3), border_radius=7)
    pygame.draw.rect(surf, (255, 246, 218), r, border_radius=7)
    pygame.draw.rect(surf, (168, 120, 74), r, 2, border_radius=7)
    A.text(surf, key, size, (r.centerx, r.centery + 1), anchor="center", color=INK, shadow=False)
    return r

def rich_width(text, size):
    w = 0; parts = text.split("SPACE")
    for i, p in enumerate(parts):
        w += A.font(size).size(p)[0]
        if i < len(parts) - 1: w += max(26, A.font(size - 4).size("SPACE")[0] + 14) + 8
    return w

def rich_line(surf, text, size, mid, color=(255, 248, 225)):
    """Text where the word SPACE is drawn as a key-cap."""
    parts = text.split("SPACE"); x = mid[0] - rich_width(text, size) // 2
    for i, p in enumerate(parts):
        if p: r = A.text(surf, p, size, (x, mid[1]), anchor="midleft", color=color); x = r.right
        if i < len(parts) - 1: r = keycap(surf, "SPACE", (x + 4, mid[1]), size - 4); x = r.right + 4

def rarity_tag(surf, text, color, pos, size=18, anchor="midtop"):
    f = A.font(size); w = f.size(text)[0] + 26; r = pygame.Rect(0, 0, w, size + 10); setattr(r, anchor, pos)
    pygame.draw.rect(surf, (40, 28, 30), r, border_radius=r.h // 2); pygame.draw.rect(surf, color, r, 2, border_radius=r.h // 2)
    A.text(surf, text, size, r.center, anchor="center", color=color, shadow=False); return r

def price_pill(surf, amount, midleft, size=22, ok=True):
    txt = "%d" % amount; w = A.font(size).size(txt)[0] + 56; r = pygame.Rect(0, 0, w, 36); r.midleft = midleft
    pygame.draw.rect(surf, (74, 48, 30), r, border_radius=18); pygame.draw.rect(surf, (255, 214, 90) if ok else (220, 110, 90), r, 2, border_radius=18)
    surf.blit(A.scaled("icon_coin", h=24), (r.left + 8, r.centery - 12)); A.text(surf, txt, size, (r.left + 40, r.centery), anchor="midleft", color=GOLD if ok else (255, 150, 130))
    return r

# ---- buttons -------------------------------------------------------------
def _btn_surface(w, h, c, enabled, hover, down):
    dark = _shade(c, 0.42); s = pygame.Surface((w, h + 6), pygame.SRCALPHA)
    pygame.draw.rect(s, dark, (0, 5, w, h), border_radius=12)                      # bottom lip
    y = 3 if down else 0
    body = _vgrad((w, h), _lift(c, 42), _shade(c, 0.86), 12); s.blit(body, (0, y))
    _blend_rect(s, (255, 255, 255, 60 if enabled else 30), (5, y + 4, w - 10, h // 2 - 4), 8)
    pygame.draw.rect(s, dark, (0, y, w, h), 3, border_radius=12)
    if hover: pygame.draw.rect(s, (255, 238, 170), (2, y + 2, w - 4, h - 4), 2, border_radius=10)
    return s

class Button:
    def __init__(self, rect, label, cb, icon=None, color=WOOD, enabled=True, size=26):
        self.rect = pygame.Rect(rect); self.label = label; self.cb = cb; self.icon = icon
        self.color = color; self.enabled = enabled; self.size = size; self.hover = False; self.down = False
    def event(self, e, audio=None):
        if e.type == pygame.MOUSEMOTION: self.hover = self.rect.collidepoint(e.pos)
        elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.rect.collidepoint(e.pos): self.down = True
        elif e.type == pygame.MOUSEBUTTONUP and e.button == 1:
            was = self.down; self.down = False
            if was and self.rect.collidepoint(e.pos):
                if self.enabled:
                    if audio: audio.play("click")
                    self.cb(); return True
                elif audio: audio.play("error")
        return False
    def draw(self, surf):
        r = self.rect; c = self.color if self.enabled else (146, 136, 126)
        key = ("btn", r.w, r.h, c, self.enabled, bool(self.hover and self.enabled), self.down)
        surf.blit(_cached(key, lambda: _btn_surface(r.w, r.h, c, self.enabled, bool(self.hover and self.enabled), self.down)), r.topleft)
        cy = r.centery + (3 if self.down else 0) - 1; left = 14 + (min(30, r.h - 14) + 6 if self.icon else 0)
        size = self.size
        while size > 13 and A.font(size).size(self.label)[0] > r.w - left - 14: size -= 1
        tx = r.centerx + (left - 14) // 2
        if self.icon:
            ic = A.scaled(self.icon, h=min(30, r.h - 14)); surf.blit(ic, ic.get_rect(midleft=(r.left + 14, cy + 1)))
        A.text(surf, self.label, size, (tx, cy), anchor="center", color=(255, 248, 225) if self.enabled else (222, 216, 206))

class Slider:
    def __init__(self, rect, value, cb):
        self.rect = pygame.Rect(rect); self.value = value; self.cb = cb; self.drag = False
    def event(self, e):
        if e.type == pygame.MOUSEBUTTONDOWN and e.button == 1 and self.rect.inflate(0, 28).collidepoint(e.pos): self.drag = True
        if e.type == pygame.MOUSEBUTTONUP: self.drag = False
        if self.drag and e.type in (pygame.MOUSEMOTION, pygame.MOUSEBUTTONDOWN):
            self.value = max(0, min(1, (e.pos[0] - self.rect.left) / self.rect.width)); self.cb(self.value)
    def draw(self, surf):
        r = self.rect; pygame.draw.rect(surf, (96, 60, 34), r.inflate(6, 6), border_radius=10)
        pygame.draw.rect(surf, (52, 34, 24), r, border_radius=8)
        f = r.copy(); f.width = int(r.width * self.value)
        if f.width > 6: surf.blit(_vgrad(f.size, (150, 226, 120), (84, 170, 70), 7), f.topleft)
        k = (r.left + int(r.width * self.value), r.centery)
        pygame.draw.circle(surf, (60, 34, 18), (k[0], k[1] + 2), 15); pygame.draw.circle(surf, FRAME, k, 15)
        pygame.draw.circle(surf, WOOD_L, k, 12); pygame.draw.circle(surf, (255, 232, 180), (k[0] - 3, k[1] - 3), 4)
        A.text(surf, "%d%%" % round(self.value * 100), 16, (r.right + 40, r.centery), anchor="center", color=INK, shadow=False, bold=False)

def bar(surf, rect, frac, color=(110, 200, 90), back=(52, 36, 28), label=None):
    rect = pygame.Rect(rect); frac = max(0, min(1, frac)); rad = max(4, rect.h // 2)
    pygame.draw.rect(surf, back, rect, border_radius=rad)
    f = rect.copy(); f.width = int(rect.width * frac)
    if f.width > rad:
        surf.blit(_cached(("barfill", f.size, color), lambda: _vgrad(f.size, _lift(color, 50), _shade(color, 0.78), rad)), f.topleft)
        _blend_rect(surf, (255, 255, 255, 70), (f.x + 3, f.y + 2, max(2, f.w - 6), max(2, f.h // 3)), 3)
    pygame.draw.rect(surf, FRAME, rect, 2, border_radius=rad)
    if label: A.text(surf, label, max(12, rect.h - 5), rect.center, anchor="center", bold=False)

def toast_list_draw(surf, toasts):
    y = 76
    for t in toasts:
        a = max(0, min(1, t["life"] / 0.4, (t["max"] - t["life"]) / 0.25 + 0.05))
        col = t.get("color", (255, 200, 80)); w = max(300, A.font(21).size(t["text"])[0] + 76); r = pygame.Rect(0, 0, w, 50); r.midtop = (640, y)
        s = pygame.Surface((r.w, r.h), pygame.SRCALPHA)
        pygame.draw.rect(s, (36, 24, 22, 236), s.get_rect(), border_radius=14)
        pygame.draw.rect(s, col, (0, 0, 9, r.h), border_top_left_radius=14, border_bottom_left_radius=14)
        pygame.draw.rect(s, col, s.get_rect(), 2, border_radius=14)
        s.set_alpha(int(255 * a)); surf.blit(s, r)
        A.text(surf, t["text"], 21, (r.centerx + 4, r.centery), anchor="center"); y += 58
