"""Procedurally synthesised audio (no external audio files needed)."""
import math, random
import numpy as np, pygame

SR = 22050

def _snd(arr):
    arr = np.clip(arr, -1, 1); a = (arr * 32767 * 0.8).astype(np.int16)
    return pygame.mixer.Sound(buffer=np.repeat(a[:, None], 2, axis=1).tobytes())

def _env(n, a=0.01, r=0.1):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR)
    if na: e[:na] = np.linspace(0, 1, na)
    if nr: e[-nr:] *= np.linspace(1, 0, nr)
    return e

def tone(freq, dur, kind="sine", vol=0.5):
    t = np.arange(int(SR * dur)) / SR
    w = np.sin(2 * np.pi * freq * t)
    if kind == "tri": w = 2 / np.pi * np.arcsin(w)
    if kind == "sq": w = np.sign(w) * 0.5
    return w * _env(len(t), 0.005, min(0.2, dur * 0.6)) * vol

def noise(dur, vol=0.4, lp=0.2):
    n = np.random.uniform(-1, 1, int(SR * dur))
    out = np.zeros_like(n); y = 0.0
    for i in range(len(n)):         # simple one-pole low-pass
        y += lp * (n[i] - y); out[i] = y
    return out * vol / max(1e-6, np.abs(out).max()) * vol / vol if False else out / max(1e-6, np.abs(out).max()) * vol

class Audio:
    def __init__(self, music=0.5, sfx=0.7):
        self.ok = True; self.music_vol, self.sfx_vol = music, sfx; self.sounds = {}
        try:
            pygame.mixer.init(SR, -16, 2, 512); pygame.mixer.set_num_channels(12)
            self._build()
        except Exception:
            self.ok = False
    def _build(self):
        S = self.sounds
        n = int(SR * 0.7); t = np.arange(n) / SR
        sw = noise(0.7, 0.6, 0.35) * np.sin(np.pi * t / 0.7) ** 2
        S["cast"] = _snd(sw)
        sp = noise(0.35, 0.8, 0.25) * np.linspace(1, 0, int(SR * 0.35)) ** 2
        S["splash"] = _snd(sp)
        S["bite"] = _snd(np.concatenate([tone(880, .09, "sq", .4), tone(1175, .12, "sq", .4)]))
        cl = np.zeros(int(SR * 0.5))
        for i in range(5):
            k = int(i * 0.09 * SR); c = tone(300 + 60 * (i % 2), 0.04, "sq", .3); cl[k:k + len(c)] += c
        S["reel"] = _snd(cl)
        arp = [523, 659, 784, 1047, 1319]
        S["catch"] = _snd(np.concatenate([tone(f, .11, "tri", .55) for f in arp] + [tone(1568, .4, "tri", .5)]))
        S["coin"] = _snd(np.concatenate([tone(988, .07, "sq", .3), tone(1319, .25, "sq", .3)]))
        S["click"] = _snd(tone(660, .05, "tri", .5))
        S["buy"] = _snd(np.concatenate([tone(523, .08, "tri", .5), tone(784, .08, "tri", .5), tone(1047, .2, "tri", .5)]))
        S["error"] = _snd(tone(180, .2, "sq", .35))
        S["levelup"] = _snd(np.concatenate([tone(f, .13, "tri", .55) for f in (392, 494, 587, 784, 988)]))
        # water ambience: slow-modulated filtered noise (loopable)
        w = noise(4.0, 0.5, 0.05); t = np.arange(len(w)) / SR
        w *= 0.6 + 0.4 * np.sin(2 * np.pi * t / 4.0 * 2)
        S["water"] = _snd(w * 0.5)
        # music: gentle pentatonic loop
        scale = [261.6, 293.7, 329.6, 392.0, 440.0, 523.3]; bpm = 84; beat = 60 / bpm
        rnd = random.Random(7); out = np.zeros(int(SR * beat * 32))
        chords = [(130.8, 196.0), (110.0, 164.8), (87.3, 130.8), (98.0, 146.8)]
        for bar in range(8):
            c = chords[bar % 4]
            for fr in c:
                s = tone(fr, beat * 4, "tri", 0.18); k = int(bar * 4 * beat * SR); out[k:k + len(s)] += s[:len(out) - k]
            for b in range(4):
                if rnd.random() < 0.75:
                    fr = rnd.choice(scale); s = tone(fr, beat * 1.2, "sine", 0.22)
                    k = int((bar * 4 + b) * beat * SR); out[k:k + len(s)] += s[:len(out) - k]
        S["music"] = _snd(out * 0.8)
        self.music_ch = pygame.mixer.Channel(0); self.amb_ch = pygame.mixer.Channel(1)
    def start_music(self):
        if not self.ok: return
        self.music_ch.play(self.sounds["music"], loops=-1); self.amb_ch.play(self.sounds["water"], loops=-1)
        self.apply()
    def apply(self):
        if not self.ok: return
        self.music_ch.set_volume(self.music_vol * 0.6); self.amb_ch.set_volume(self.sfx_vol * 0.25)
    def play(self, name):
        if self.ok and name in self.sounds:
            ch = pygame.mixer.find_channel()
            if ch: ch.set_volume(self.sfx_vol); ch.play(self.sounds[name])
