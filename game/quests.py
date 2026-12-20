"""Quest board: 3 rotating quests with coin rewards."""
import random
from .settings import RARITIES

TEMPLATES = [  # kind, text, (goal range), reward per goal unit
 ("catch", "Catch %d fish", (3, 8), 25),
 ("rare", "Catch %d Rare or better fish", (1, 3), 90),
 ("night", "Catch %d fish at night", (2, 4), 60),
 ("heavy", "Catch %d fish over 3 kg", (1, 3), 70),
 ("perfect", "Land %d perfect catches", (1, 3), 80),
 ("earn", "Earn %d coins from selling", (150, 600), 0.4),
]

def new_quest(save):
    kinds = [q["t"] for q in save["quests"]]
    pool = [t for t in TEMPLATES if t[0] not in kinds] or TEMPLATES
    k, text, (lo, hi), rw = random.choice(pool)
    goal = random.randint(lo, hi)
    if k == "earn": goal = int(round(goal, -1))
    return {"t": k, "text": text % goal, "goal": goal, "p": 0, "reward": int(goal * rw) + 20}

def ensure(save):
    save.setdefault("quests", [])
    while len(save["quests"]) < 3: save["quests"].append(new_quest(save))

def event(save, kind, amount=1):
    """Advance quests; returns list of (text, reward) completed (reward paid, quest replaced)."""
    ensure(save); done = []
    for i, q in enumerate(save["quests"]):
        if q["t"] == kind:
            q["p"] += amount
            if q["p"] >= q["goal"]:
                save["coins"] += q["reward"]; save["stats"]["coins_earned"] += q["reward"]
                done.append((q["text"], q["reward"])); save["quests"][i] = None
    save["quests"] = [q for q in save["quests"] if q]; ensure(save)
    return done
