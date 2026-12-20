"""Fishing state machine + reeling mini-game (no rendering here)."""
import random
from .fish import FISH_LIST, FISH
from .locations import LOC
from .economy import RODS, BAITS, BOATS
from .settings import RARITIES

IDLE, CASTING, WAITING, BITE, REEL, RESULT = range(6)

class Fishing:
    def __init__(self, save, world, audio):
        self.save, self.world, self.audio = save, world, audio
        self.state = IDLE; self.timer = 0.0; self.fish = None; self.weight = 0.0
        self.caught = False; self.perfect = False; self.msg = ""; self.result_t = 0.0
        self.bite_window = 1.2; self.wait_total = 0.0
        # mini-game
        self.bar_w = 600; self.zone = 0; self.zone_v = 0; self.zone_w = 120
        self.fpos = 0; self.ftarget = 0; self.ftimer = 0; self.progress = 0.3
        self.off_time = 0.0; self.reel_time = 0.0; self.holding = False

    # ---- helpers
    def luck(self):
        b = BAITS.get(self.save["bait"]); lk = b[2] if b else 0.0
        if "sunhat" in self.save["equipment"]: lk += 0.1
        return lk
    def bite_speed(self):
        r = RODS[self.save["rod"]][4]; b = BAITS.get(self.save["bait"]); bs = b[3] if b else 0.7
        if "lantern" in self.save["equipment"] and self.world.period == "Night": bs *= 1.25
        from .extras import pet_mult
        return r * bs * self.world.bite_mult() * pet_mult(self.save, "cat")

    def pick_fish(self):
        loc = LOC[self.save["location"]]
        pool = [f for f in FISH_LIST if f.habitat == loc.name and self.world.period in f.times]
        if not pool: pool = [f for f in FISH_LIST if f.habitat == loc.name]
        lk = self.luck(); weights = []
        for f in pool:
            idx = RARITIES.index(f.rarity)
            weights.append(max(0.01, loc.rarity_weights.get(f.rarity, 1) * (1 + lk * idx)))
        # weight within same rarity split evenly
        return random.choices(pool, weights)[0]

    # ---- actions
    def press(self):
        s = self.state
        if s == IDLE: self.cast()
        elif s == WAITING:
            self.msg = "Too early! Wait for a bite."; self.reel_in_empty()
        elif s == BITE: self.start_reel()
        elif s == RESULT and self.result_t > 0.6: self.state = IDLE
    def cast(self):
        from .inventory import use_bait
        self.state = CASTING; self.timer = 0.7; self.msg = ""; self.audio.play("cast")
        self.wait_total = random.uniform(2.5, 8.0) / self.bite_speed()
    def reel_in_empty(self):
        self.state = IDLE; self.audio.play("reel")
    def start_reel(self):
        from .inventory import use_bait
        use_bait(self.save)
        self.state = REEL; self.audio.play("reel")
        f = self.fish
        self.zone_w = max(56, int(135 * RODS[self.save["rod"]][5] * (1.0 - 0.5 * f.difficulty) * __import__("game.extras", fromlist=["x"]).pet_mult(self.save, "frog")))
        self.zone = (self.bar_w - self.zone_w) / 2; self.zone_v = 0
        self.fpos = self.bar_w / 2; self.ftarget = self.fpos; self.ftimer = 0
        self.progress = 0.3; self.off_time = 0; self.reel_time = 0

    def update(self, dt, holding):
        s = self.state; self.holding = holding
        if s == CASTING:
            self.timer -= dt
            if self.timer <= 0:
                self.state = WAITING; self.timer = self.wait_total
                self.fish = self.pick_fish(); self.audio.play("splash")
        elif s == WAITING:
            self.timer -= dt
            if self.timer <= 0:
                self.state = BITE; self.timer = self.bite_window + 0.2 * RODS[self.save["rod"]][5]
                self.audio.play("bite")
        elif s == BITE:
            self.timer -= dt
            if self.timer <= 0:
                self.msg = "The fish got away..."; self.state = IDLE
        elif s == REEL: self.update_reel(dt, holding)
        elif s == RESULT: self.result_t += dt

    def update_reel(self, dt, holding):
        f = self.fish; self.reel_time += dt
        # zone physics: hold = accelerate right, release = fall left
        acc = 900 if holding else -700
        self.zone_v += acc * dt; self.zone_v *= (1 - 2.2 * dt)
        self.zone += self.zone_v * dt
        if self.zone < 0: self.zone, self.zone_v = 0, abs(self.zone_v) * 0.3
        if self.zone > self.bar_w - self.zone_w: self.zone, self.zone_v = self.bar_w - self.zone_w, -abs(self.zone_v) * 0.3
        # fish AI
        self.ftimer -= dt
        if self.ftimer <= 0:
            self.ftarget = random.uniform(30, self.bar_w - 30)
            self.ftimer = random.uniform(0.4, 1.4) * (1.2 - 0.6 * f.difficulty)
        speed = 120 + 220 * f.difficulty
        d = self.ftarget - self.fpos
        self.fpos += max(-speed * dt, min(speed * dt, d))
        inside = self.zone <= self.fpos <= self.zone + self.zone_w
        strength = RODS[self.save["rod"]][6] * (1.2 if "net" in self.save["equipment"] else 1.0)
        if inside: self.progress += (0.19 + 0.05 * strength) * dt
        else:
            self.progress -= (0.12 + 0.2 * f.difficulty) / (0.6 + 0.4 * strength) * dt; self.off_time += dt
        if self.progress >= 1.0: self.finish(True)
        elif self.progress <= 0: self.finish(False)

    def roll_treasure(self):
        sv = self.save; self.treasure = ""
        if random.random() < 0.09:
            sv["treasures"] += 1; r = random.random()
            if r < 0.6:
                c = random.randint(40, 120) + 15 * sv["level"]; sv["coins"] += c; sv["stats"]["coins_earned"] += c; self.treasure = "Treasure chest! +%d coins" % c
            elif r < 0.9:
                b = random.choice(list(BAITS)); sv["baits"][b] = sv["baits"].get(b, 0) + 3; self.treasure = "Treasure chest! 3x %s bait" % BAITS[b][0]
            else:
                c = 500 + 50 * sv["level"]; sv["coins"] += c; sv["stats"]["coins_earned"] += c; self.treasure = "JACKPOT chest! +%d coins" % c

    def finish(self, ok):
        from .inventory import add_fish, add_xp
        from .achievements import check
        f = self.fish; self.caught = ok; self.result_t = 0; self.state = RESULT
        if ok:
            self.weight = random.uniform(f.wmin, f.wmax) ** 1.0
            self.perfect = self.off_time < 0.15 * max(self.reel_time, 0.1) and f.difficulty >= 0.3
            if add_fish(self.save, f.id, self.weight, self.perfect):
                self.value = self.save["fish_inv"][-1]["v"]
                self.msg = "You caught a %s! (%.2f kg)" % (f.name, self.weight)
                from . import quests
                sv = self.save; sv["streak"] += 1; sv["best_streak"] = max(sv["best_streak"], sv["streak"])
                bonus = min(20, 2 * (sv["streak"] - 1)); self.bonus_xp = bonus
                ups = add_xp(sv, f.xp + (10 if self.perfect else 0) + bonus)
                qd = quests.event(sv, "catch")
                if f.rarity not in ("Common", "Uncommon"): qd += quests.event(sv, "rare")
                if self.world.period == "Night": qd += quests.event(sv, "night")
                if self.weight > 3: qd += quests.event(sv, "heavy")
                if self.perfect: qd += quests.event(sv, "perfect")
                self.quest_done = qd; self.roll_treasure()
                self.levelups = ups; self.audio.play("catch")
            else:
                self.caught = False; self.msg = "Storage full! Sell some fish."
            self.new_ach = check(self.save)
        else:
            self.save["stats"]["escaped"] += 1; self.save["streak"] = 0; self.quest_done = []; self.treasure = ""; self.msg = "The %s escaped!" % f.name
            self.perfect = False; self.new_ach = []; self.levelups = 0
        self.fish_new = ok and self.save["collection"][f.id]["count"] == 1
