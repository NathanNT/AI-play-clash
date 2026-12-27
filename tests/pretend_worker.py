"""The invented engine of exam/pretend.py, behind the very words that clash-battle-engine exchanges with the real one. Its own client then drives it without knowing.

    python pretend_worker.py [die after so many steps]
"""

import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from exam import pretend as P

# The commands of the game, as attack_plan.py of clash-battle-engine writes them.
CODES = {0x1F1A: P.PLACE, 0x1E33: P.PLACE, 0x1D47: P.CAST, 0x1B94: P.POWER, 0x1EAF: P.OPEN, 0x1EA0: P.CASTLE, 0x1E50: P.AGAIN}
ABLE = ("version", "viewVersion", "actorsVersion", "actorVisualsVersion", "liveVersion", "projectilesVersion", "spellsVersion", "defensesVersion", "recallVersion", "districtReplayVersion")


def main():
    source, battle, steps = sys.stdin.buffer, None, 0
    last = int(sys.argv[1]) if len(sys.argv) > 1 else None

    def say(answer):
        sys.stdout.write(json.dumps({"status": 0, **answer}) + "\n")
        sys.stdout.flush()

    say({"pid": os.getpid(), "visualSamples": 1536, **dict.fromkeys(ABLE, 1)})
    while line := source.readline().split():
        what, numbers = line[0].decode(), [int(word) for word in line[1:]]
        if what == "QUIT":
            return
        if what == "LOAD":
            battle = P.Battle(json.loads(source.read(numbers[0])))
            say(battle.live_step(0))
        elif what == "LIVE":
            target, fields, size = numbers
            commands = json.loads(source.read(size))["cmd"] if size else ()
            steps += 1
            if last is not None and steps > last:
                os._exit(3)                                             # an engine that dies in the middle of a battle
            for command in commands:
                command["ct"] = CODES[command["ct"]]
                command["c"].setdefault("d", 0)
            asked = dict(zip(("buildings", "actors", "actor_health", "projectiles", "spells", "defenses", "recalls", "actor_visuals"), (bool(fields >> bit & 1) for bit in range(8))))
            say(battle.live_step(target, commands, **asked))
        elif what == "RESET":
            say(battle.reset())
        else:                                                           # CLOSE, STATE
            say(battle.live_step(battle.tick) if what == "STATE" else {})


if __name__ == "__main__":
    main()
