from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List, Dict, Optional
from datetime import datetime, timedelta
from fastapi.middleware.cors import CORSMiddleware
import json, os, random

app = FastAPI(title="Solo Leveling: Thanu's Complete Block System")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class TimeShiftRequest(BaseModel):
    task_id: int
    new_start_time: str  # "HH:MM"

# ─────────────────────────────────────────────────────────────────
#  STAT GROWTH TABLE
# ─────────────────────────────────────────────────────────────────
STAT_GROWTH = {
    "INT": {"INT": 3, "AGI": 1, "VIT": 1, "STR": 0},
    "STR": {"STR": 3, "VIT": 2, "AGI": 1, "INT": 0},
    "AGI": {"AGI": 3, "STR": 1, "VIT": 1, "INT": 0},
    "VIT": {"VIT": 3, "STR": 1, "AGI": 1, "INT": 1},
}

# ─────────────────────────────────────────────────────────────────
#  BRUTAL STRIKE MESSAGE POOLS  (3 per dungeon slot)
#  Keys match the last digit of base quest ID (1-5)
# ─────────────────────────────────────────────────────────────────
STRIKE_POOLS = {
    1: [  # Morning Coding Focus
        "MORNING BREACH — CONFIRMED. 05:30 was your covenant with greatness. You dishonoured it. "
        "While you were rotting in bed, someone else was already 2 hours deep into their craft. "
        "The gap just widened. You did that.",

        "EARLY WINDOW — OBLITERATED. You had silence, no one asking anything of you, no noise. "
        "The perfect hunting ground. You wasted it scrolling or sleeping like someone with no target. "
        "Hunters who sleep past dawn are prey by noon.",

        "COGNITIVE DESERTION LOGGED. The morning block doesn't come back. That focus, that stillness "
        "before the world woke up — gone. You didn't just miss a task. You chose comfort over "
        "becoming someone dangerous. Enjoy how that choice sits in your chest tonight.",
    ],
    2: [  # Full Stack Class
        "FULL STACK FAILURE — DOCUMENTED. Class ran. You either zoned out, skipped, or half-assed it. "
        "Your peers absorbed syntax, patterns, real-world logic. You absorbed nothing. "
        "The syllabus moved forward without you. It does not wait.",

        "KNOWLEDGE GAP WIDENED. Every session you miss isn't just lost time — it's compounding debt. "
        "MongoDB, APIs, Dev pipelines — this is the foundation. You just let cracks form in it. "
        "Buildings collapse from weak foundations, Thanu. So do careers.",

        "PROFESSIONAL STAGNATION CONFIRMED. You sat in or near a 4-hour learning block and have nothing "
        "to show for it. No notes. No code. No understanding. Someone else at that exact same class "
        "is going to outpace you at your future job because they showed up mentally. You didn't.",
    ],
    3: [  # Cloud / AI Session
        "INFRASTRUCTURE DERELICTION. The Cloud/AI session ran its course and you let it slip by "
        "untouched. The industry is shifting under your feet in real time. You couldn't spare "
        "2 hours to understand how the servers that run the world actually work. Noted.",

        "TECHNICAL COWARDICE — LOGGED. Cloud is not optional anymore. AI is not a buzzword. "
        "These are the tools that separate people who build the future from people who ask "
        "the future for a job. You chose to be on the wrong side of that line today.",

        "SESSION ABANDONED. The deadline passed. You didn't engage. This wasn't hard — it was scheduled, "
        "it was structured, all you had to do was sit and absorb. That was too much apparently. "
        "Remember this feeling when opportunities ask for skills you never built.",
    ],
    4: [  # Iron Gate Workout
        "PHYSICAL COWARDICE — CONFIRMED. The Iron Gate stood open. You chose to walk past it. "
        "Your body is the machine everything else runs on. You just skipped maintenance. "
        "A dull, soft machine produces dull, soft output. That's what you're optimising for today.",

        "BODY ABANDONED. One hour. That's all the Iron Gate asks. 3600 seconds to build something "
        "real in your physical form. You couldn't give it that. Your future self — the one who "
        "needs energy, discipline, and a body that doesn't break down — is watching this. Disgusted.",

        "THE GATE CLOSED WITHOUT YOU. Discipline is forged physically first, mentally second. "
        "You just skipped the forge. Every elite performer you admire has one thing in common: "
        "they did not skip the hard physical work on days they didn't feel like it. You are not them. "
        "Not today.",
    ],
    5: [  # Project Active Block
        "PROJECT BLOCK — TERMINATED. 7 PM to 9 PM. Two full hours to build something real, "
        "something that has your name on it. Instead you produced nothing. No commits. No progress. "
        "Your portfolio is exactly as empty as it was yesterday. You did that.",

        "BUILDER MODE — NEVER ACTIVATED. This was your time to create, not consume. The project "
        "doesn't build itself during the other 22 hours. You had a dedicated war room and you "
        "abandoned it. The idea stays an idea forever if you keep choosing this.",

        "EXECUTION FAILURE. Ideas are worthless. Plans are worthless. Only what you actually build "
        "exists in the real world. Tonight you confirmed that your dreams are just dreams — "
        "because you won't sit down and make them real. Two hours, Thanu. You couldn't give two hours.",
    ],
}

# Rank titles based on streak
STREAK_TITLES = {
    0:  "The E-Rank Awakened",
    1:  "Gate Entrant",
    3:  "Dungeon Diver",
    5:  "Shadow Soldier",
    7:  "Iron Willed Hunter",
    10: "Sovereign of the Gate",
    14: "The Unstoppable",
    21: "Shadow Monarch's Heir",
    30: "MONARCH — RANK ASCENDED",
}

def get_title_for_streak(streak: int) -> str:
    title = STREAK_TITLES[0]
    for threshold in sorted(STREAK_TITLES):
        if streak >= threshold:
            title = STREAK_TITLES[threshold]
    return title

# ─────────────────────────────────────────────────────────────────
#  MASTER SCHEDULE TEMPLATE
# ─────────────────────────────────────────────────────────────────
def build_master_template() -> Dict:
    mon = [
        {"id": 101, "name": "Morning Coding Focus",            "type": "INT", "base_start": "05:30", "base_deadline": "07:30"},
        {"id": 102, "name": "devlops/mongodb",  "type": "INT", "base_start": "09:30", "base_deadline": "13:30"},
        {"id": 103, "name": "Cloud Computing Session",         "type": "INT", "base_start": "14:10", "base_deadline": "16:30"},
        {"id": 104, "name": "The Iron Gate (Workout Routine)", "type": "STR", "base_start": "17:30", "base_deadline": "18:30"},
        {"id": 105, "name": "Project Active Block",            "type": "INT", "base_start": "19:00", "base_deadline": "21:00"},
    ]
    tue = [
        {"id": 201, "name": "Morning Coding Focus",             "type": "INT", "base_start": "05:00", "base_deadline": "07:00"},
        {"id": 202, "name": "Full Stack Practical Application", "type": "INT", "base_start": "09:30", "base_deadline": "13:30"},
        {"id": 203, "name": "Artificial Intelligence Study",    "type": "INT", "base_start": "14:10", "base_deadline": "16:30"},
        {"id": 204, "name": "The Iron Gate (Workout Routine)",  "type": "STR", "base_start": "17:30", "base_deadline": "18:30"},
        {"id": 205, "name": "Project Active Block",             "type": "INT", "base_start": "19:00", "base_deadline": "21:00"},
    ]
    def mirror(base, offset):
        return [dict(q, id=q["id"] + offset) for q in base]
    return {
        "Mon": mon,
        "Tue": tue,
        "Wed": mirror(mon, 20),
        "Thu": mirror(tue, 20),
        "Fri": mirror(mon, 40),
        "Sat": mirror(tue, 40),
        "Sun": [],
    }

MASTER_TEMPLATE = build_master_template()

# ─────────────────────────────────────────────────────────────────
#  PLAYER
# ─────────────────────────────────────────────────────────────────
class PlayerStatus:
    DATA_FILE = "player_data.json"

    def __init__(self):
        self.name = "Thanu"
        self.penalty_active   = False
        self.active_penalties: List[str] = []
        self.schedule = self._fresh_schedule()
        self._load()

    def _fresh_schedule(self) -> Dict:
        sched = {}
        for day, quests in MASTER_TEMPLATE.items():
            sched[day] = [dict(q, completed=False, shifted_start=None) for q in quests]
        return sched

    def _today_key(self) -> str:
        return datetime.now().strftime("%a")

    def _quest_by_id(self, quest_id: int):
        return next((q for q in self.schedule.get(self._today_key(), []) if q["id"] == quest_id), None)

    # ── persistence ──────────────────────────────────────────────
    def _load(self):
        default_stats = {"STR": 10, "AGI": 10, "INT": 10, "VIT": 10}
        if not os.path.exists(self.DATA_FILE):
            self.level = 1; self.exp = 0; self.exp_to_next_level = 100
            self.stats = default_stats.copy(); self.rank = "E"; self.gear_level = 0
            self.completion_log: Dict[str, List[int]] = {}
            self.shift_log: Dict[str, Dict[str, str]] = {}
            self.streak = 0
            self.last_full_clear_date = ""
            self.total_dungeons_missed = 0
            self.missed_log: Dict[str, List[str]] = {}
            self._save(); return

        try:
            with open(self.DATA_FILE, "r") as f:
                data = json.load(f)
            self.level             = data.get("level", 1)
            self.exp               = data.get("exp", 0)
            self.exp_to_next_level = data.get("exp_to_next_level", 100)
            self.stats             = data.get("stats", default_stats.copy())
            self.rank              = data.get("rank", "E")
            self.gear_level        = data.get("gear_level", 0)
            self.completion_log    = data.get("completion_log", {})
            self.shift_log         = data.get("shift_log", {})
            self.streak            = data.get("streak", 0)
            self.last_full_clear_date = data.get("last_full_clear_date", "")
            self.total_dungeons_missed = data.get("total_dungeons_missed", 0)
            self.missed_log        = data.get("missed_log", {})
        except Exception:
            self.level = 1; self.exp = 0; self.exp_to_next_level = 100
            self.stats = default_stats.copy(); self.rank = "E"; self.gear_level = 0
            self.completion_log = {}; self.shift_log = {}
            self.streak = 0; self.last_full_clear_date = ""; self.total_dungeons_missed = 0
            self.missed_log = {}

        today = datetime.now().strftime("%Y-%m-%d")
        completed_ids = set(self.completion_log.get(today, []))
        shifts = self.shift_log.get(today, {})
        for q in self.schedule.get(self._today_key(), []):
            if q["id"] in completed_ids: q["completed"] = True
            if str(q["id"]) in shifts: q["shifted_start"] = shifts[str(q["id"])]
        self._update_rank()

    def _save(self):
        with open(self.DATA_FILE, "w") as f:
            json.dump({
                "level": self.level, "exp": self.exp,
                "exp_to_next_level": self.exp_to_next_level,
                "stats": self.stats, "rank": self.rank,
                "gear_level": self.gear_level,
                "completion_log": self.completion_log,
                "shift_log": self.shift_log,
                "streak": self.streak,
                "last_full_clear_date": self.last_full_clear_date,
                "total_dungeons_missed": self.total_dungeons_missed,
                "missed_log": self.missed_log,
            }, f, indent=4)

    def _update_rank(self):
        lvl = self.level
        if   lvl >= 75: self.rank = "S"
        elif lvl >= 50: self.rank = "A"
        elif lvl >= 30: self.rank = "B"
        elif lvl >= 15: self.rank = "C"
        elif lvl >= 5:  self.rank = "D"
        else:           self.rank = "E"

    # ── strike message ───────────────────────────────────────────
    def _get_strike(self, task_name: str, task_id: int) -> str:
        # Map any mirrored ID back to a slot key 1-5
        slot = task_id % 100
        while slot > 10:
            slot -= 20
        slot = max(1, min(5, slot))
        pool = STRIKE_POOLS.get(slot, [f"BLOCK TIMEOUT: '{task_name}' deadline passed. No excuses."])
        return random.choice(pool)

    # ── business logic ───────────────────────────────────────────
    def complete_quest(self, quest_id: int):
        quest = self._quest_by_id(quest_id)
        if not quest:
            raise HTTPException(status_code=404, detail="Quest not found.")
        if quest["completed"]:
            return {"status": "Already cleared", "stat_gains": {}, "level_up": False, "boss_rush": False}

        quest["completed"] = True
        growth = STAT_GROWTH.get(quest["type"], {"INT":1,"STR":1,"AGI":1,"VIT":1})
        for stat, delta in growth.items():
            self.stats[stat] = self.stats.get(stat, 10) + delta

        self.exp += 35
        level_up = False
        if self.exp >= self.exp_to_next_level:
            self.exp -= self.exp_to_next_level
            self.level += 1
            self.exp_to_next_level = int(self.exp_to_next_level * 1.2)
            self._update_rank()
            level_up = True

        today = datetime.now().strftime("%Y-%m-%d")
        self.completion_log.setdefault(today, [])
        if quest_id not in self.completion_log[today]:
            self.completion_log[today].append(quest_id)

        # Boss Rush check: all dungeons cleared today?
        today_quests = self.schedule.get(self._today_key(), [])
        all_cleared = all(q["completed"] for q in today_quests) and len(today_quests) > 0
        boss_rush = False
        if all_cleared and self.last_full_clear_date != today:
            self.last_full_clear_date = today
            bonus_exp = 50
            self.exp += bonus_exp
            boss_rush = True
            # Streak logic
            yesterday = (datetime.now() - timedelta(days=1)).strftime("%Y-%m-%d")
            prev_clear = self.completion_log.get(yesterday, [])
            yesterday_quests = [q for q in MASTER_TEMPLATE.get(
                (datetime.now() - timedelta(days=1)).strftime("%a"), [])
            ]
            if len(prev_clear) >= len(yesterday_quests) and len(yesterday_quests) > 0:
                self.streak += 1
            elif len(yesterday_quests) == 0:  # Sunday rest day keeps streak
                self.streak += 1
            else:
                self.streak = 1  # broken streak, reset to 1 (today counts)
            # Handle level up from bonus exp
            if self.exp >= self.exp_to_next_level:
                self.exp -= self.exp_to_next_level
                self.level += 1
                self.exp_to_next_level = int(self.exp_to_next_level * 1.2)
                self._update_rank()
                level_up = True

        self._save()
        return {
            "status": "Cleared",
            "stat_gains": growth,
            "level_up": level_up,
            "boss_rush": boss_rush,
            "new_level": self.level,
        }

    def shift_quest(self, quest_id: int, new_start_time: str):
        quest = self._quest_by_id(quest_id)
        if not quest:
            raise HTTPException(status_code=404, detail="Node missing.")
        now = datetime.now()
        base_dt = datetime.combine(now.date(), datetime.strptime(quest["base_start"], "%H:%M").time())
        if now >= base_dt:
            raise HTTPException(status_code=400, detail="TIMELINE LOCK: Cannot shift after start window opens.")
        new_dt = datetime.combine(now.date(), datetime.strptime(new_start_time, "%H:%M").time())
        if new_dt < base_dt or new_dt > base_dt + timedelta(hours=2):
            raise HTTPException(status_code=400, detail="SHIFT LIMIT: Max time shift is 2 hours forward.")
        quest["shifted_start"] = new_start_time
        today = datetime.now().strftime("%Y-%m-%d")
        self.shift_log.setdefault(today, {})[str(quest_id)] = new_start_time
        self._save()
        return {"message": "Timeline adjusted."}

    def get_status(self):
        day = self._today_key()
        now = datetime.now()
        today_quests = self.schedule.get(day, [])
        self.active_penalties = []; self.penalty_active = False
        missed_count = 0
        today = datetime.now().strftime("%Y-%m-%d")
        already_logged_misses = set(self.missed_log.get(today, []))

        for q in today_quests:
            if q["completed"]: continue
            if q["shifted_start"]:
                dur = datetime.strptime(q["base_deadline"],"%H:%M") - datetime.strptime(q["base_start"],"%H:%M")
                dead_time = (datetime.strptime(q["shifted_start"],"%H:%M") + dur).time()
            else:
                dead_time = datetime.strptime(q["base_deadline"],"%H:%M").time()
            if now > datetime.combine(now.date(), dead_time):
                self.penalty_active = True
                self.active_penalties.append(self._get_strike(q["name"], q["id"]))
                # Only count and log this miss if not already recorded today
                if q["name"] not in already_logged_misses:
                    missed_count += 1
                    self.missed_log.setdefault(today, [])
                    self.missed_log[today].append(q["name"])
                    already_logged_misses.add(q["name"])

        self.total_dungeons_missed += missed_count  # accumulate lifetime misses
        completed_count = sum(1 for q in today_quests if q["completed"])
        total_count = len(today_quests)
        self.gear_level = 0 if self.penalty_active else min(completed_count, 3)
        self._save()

        title = get_title_for_streak(self.streak)

        return {
            "name":               self.name,
            "title":              title,
            "rank":               self.rank,
            "level":              self.level,
            "exp":                self.exp,
            "exp_to_next_level":  self.exp_to_next_level,
            "gear_level":         self.gear_level,
            "stats":              self.stats,
            "quests":             today_quests,
            "penalty_active":     self.penalty_active,
            "active_penalties":   self.active_penalties,
            "streak":             self.streak,
            "completed_today":    completed_count,
            "total_today":        total_count,
            "total_dungeons_missed": self.total_dungeons_missed,
            "missed_log":         self.missed_log,
        }


player = PlayerStatus()

@app.get("/api/status")
def get_status():
    return player.get_status()

@app.post("/api/quest/complete/{quest_id}")
def complete_quest(quest_id: int):
    return player.complete_quest(quest_id)

@app.post("/api/quest/shift")
def shift_quest(req: TimeShiftRequest):
    return player.shift_quest(req.task_id, req.new_start_time)