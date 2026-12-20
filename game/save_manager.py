"""JSON save system with atomic writes, backup and corruption recovery."""
import json, os, shutil, time
from .settings import save_dir

DEFAULT = {
    "version": 1, "coins": 50, "level": 1, "xp": 0, "location": "lake",
    "unlocked": ["lake"], "rod": "twig", "bait": "none",
    "owned_rods": ["twig"], "baits": {"worm": 5}, "equipment": [],
    "boat": 0, "storage_lvl": 0, "fish_inv": [], "collection": {},
    "stats": {"caught": 0, "coins_earned": 0, "largest": 0.0, "largest_name": "", "escaped": 0, "perfect": 0},
    "achievements": [], "time_of_day": 0.25, "weather": "Sunny",
    "settings": {"music": 0.5, "sfx": 0.7, "fullscreen": False, "animations": True, "size": [1280, 720]},
    "play_time": 0.0, "quests": [], "pets": [], "pet": "", "tourney": None, "aquarium": {"fish": [], "lvl": 0, "stash": 0.0}, "streak": 0, "best_streak": 0, "treasures": 0,
}

class SaveManager:
    def __init__(self):
        self.path = os.path.join(save_dir(), "save.json")
        self.bak = self.path + ".bak"

    def exists(self):
        return os.path.exists(self.path) or os.path.exists(self.bak)

    def _merge(self, base, data):
        out = json.loads(json.dumps(base))
        for k, v in data.items():
            if k in out and isinstance(out[k], dict) and isinstance(v, dict):
                out[k].update(v)
            else:
                out[k] = v
        return out

    def load(self):
        for p in (self.path, self.bak):
            try:
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                if not isinstance(data, dict): raise ValueError("bad save")
                return self._merge(DEFAULT, data)
            except (OSError, ValueError, json.JSONDecodeError):
                continue
        if os.path.exists(self.path):   # keep corrupted file for inspection
            try: shutil.move(self.path, self.path + ".corrupt-%d" % int(time.time()))
            except OSError: pass
        return json.loads(json.dumps(DEFAULT))

    def save(self, data):
        tmp = self.path + ".tmp"
        try:
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=1)
            if os.path.exists(self.path): shutil.copyfile(self.path, self.bak)
            os.replace(tmp, self.path)
            return True
        except OSError:
            return False

    def delete(self):
        for p in (self.path, self.bak):
            try: os.remove(p)
            except OSError: pass
