"""Global constants and path helpers (PyInstaller-safe)."""
import os, sys

WIDTH, HEIGHT = 1280, 720
FPS = 60
TITLE = "Fishing Tales"

def resource_path(*parts):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    return os.path.join(base, *parts)

def save_dir():
    root = os.environ.get("APPDATA") or os.path.expanduser("~/.local/share")
    d = os.path.join(root, "FishingTales")
    os.makedirs(d, exist_ok=True)
    return d

RARITIES = ["Common", "Uncommon", "Rare", "Epic", "Legendary", "Mythical"]
RARITY_COLORS = {
    "Common": (200, 200, 200), "Uncommon": (110, 220, 110), "Rare": (90, 160, 255),
    "Epic": (200, 110, 255), "Legendary": (255, 190, 50), "Mythical": (255, 90, 120),
}
TIMES = ["Morning", "Afternoon", "Evening", "Night"]
WEATHERS = ["Sunny", "Cloudy", "Rainy", "Foggy"]
