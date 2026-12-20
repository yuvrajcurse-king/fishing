"""Cached asset loading, tinting and font helpers."""
import os, pygame
from .settings import resource_path

_img, _scaled, _fonts = {}, {}, {}
FOLDERS = ("sprites", "ui", "tiles", "backgrounds")

def img(name):
    if name not in _img:
        for f in FOLDERS:
            p = resource_path("assets", f, name + ".png")
            if os.path.exists(p):
                _img[name] = pygame.image.load(p).convert_alpha(); break
        else:
            s = pygame.Surface((32, 32), pygame.SRCALPHA); s.fill((255, 0, 255, 120)); _img[name] = s
    return _img[name]

def scaled(name, w=None, h=None, factor=None):
    s = img(name)
    if factor: w, h = int(s.get_width() * factor), int(s.get_height() * factor)
    elif w and not h: h = int(s.get_height() * w / s.get_width())
    elif h and not w: w = int(s.get_width() * h / s.get_height())
    key = (name, w, h)
    if key not in _scaled: _scaled[key] = pygame.transform.smoothscale(s, (w, h))
    return _scaled[key]

def fish_img(f, h=None, w=None):
    key = ("fish", f.id, h, w)
    if key not in _scaled:
        s = img(f.sprite).copy()
        if f.tint:
            t = pygame.Surface(s.get_size(), pygame.SRCALPHA); t.fill(f.tint + (255,))
            s.blit(t, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
            # keep some brightness
            b = pygame.Surface(s.get_size(), pygame.SRCALPHA); b.fill((50, 50, 50, 0))
            s.blit(b, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
        if h or w:
            if h and not w: w = int(s.get_width() * h / s.get_height())
            elif w and not h: h = int(s.get_height() * w / s.get_width())
            s = pygame.transform.smoothscale(s, (w, h))
        _scaled[key] = s
    return _scaled[key]

def silhouette(f, h):
    key = ("sil", f.id, h)
    if key not in _scaled:
        base = fish_img(f, h=h); m = pygame.mask.from_surface(base, 100)
        out = pygame.Surface(base.get_size(), pygame.SRCALPHA)
        m.to_surface(out, setcolor=(30, 40, 60, 255), unsetcolor=None)
        _scaled[key] = out
    return _scaled[key]

def font(size, bold=True):
    k = (size, bold)
    if k not in _fonts:
        p = resource_path("assets", "fonts", "LilitaOne-Regular.ttf" if bold else "Lato-Bold.ttf")
        try: _fonts[k] = pygame.font.Font(p, int(size * 1.08) if bold else size)
        except Exception: _fonts[k] = pygame.font.SysFont("trebuchetms,segoeui,verdana,dejavusans,arial", size, bold=bold)
    return _fonts[k]

def text(surf, s, size, pos, color=(255, 248, 225), anchor="topleft", shadow=True, bold=True):
    f = font(size, bold); img_ = f.render(str(s), True, color)
    r = img_.get_rect(); setattr(r, anchor, pos)
    if shadow:
        sh = f.render(str(s), True, (46, 26, 14)); o = 1 if size < 20 else 2; surf.blit(sh, r.move(o, o + (1 if size >= 24 else 0)))
    surf.blit(img_, r); return r

def wrap(s, size, width):
    f = font(size, False); words = s.split(); lines, cur = [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if f.size(t)[0] <= width: cur = t
        else: lines.append(cur); cur = w
    if cur: lines.append(cur)
    return lines
