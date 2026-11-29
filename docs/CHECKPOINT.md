# Current-work checkpoint (update before stopping)

- **Workflow:** docs/WORKFLOW.md (the owner's method, for the whole project).
- **Package:** M10, the vehicle lifecycle. Contract: docs/contracts/vehicle_pilot.md.
- **Recovered:** 0x420/0x456 states, post draw, move 0x480 (arrival, path follower, watchdog), exit timer, the raider filter (08925E98).
- **Unresolved:**
  - 0892CC00 (clears +329: when?);
  - 0x41F track/hover tanks and 0x423 walkers;
  - the post nav point;
  - the vehicle push split;
  - the throttle mapping.
- **Files:** engine/app/play.c (pilot_0x420, pilot_post_draw, bot_drive's 0x420 block, vehicles_push, the raider test), engine/app/play.h.
- **Tests:**
  - Original trace: `python3 tools/harness/drive.py --planet 0 --program idle --spawn 0 --frames 10800 --out DIR --gdb tools/harness/gdb/vehicle_lifecycle.py` (gives /tmp/vehicle_lifecycle.log).
  - Aurek: `cd <game dir>; AK_TEST_SPAWN=152.2,1.49,106.8,0,1 AK_DEBUG_BOTS=1 AK_DEBUG_COMMANDER=1 AK_DEBUG_PILOT=1 AK_DEBUG_BOTVEH=1 AK_LEVEL="CLASSIC BOZ_PITY" AK_PLAY=1 AK_FRONTEND=0 AK_PLAY_MENUS=1 AK_FE_KEYS2="X,X" AK_TEAM=2 AK_TEST_WARMUP=590 AK_SEED=n ... aurek_viewer`.
  - Summary: `tools/harness/analysis/aurek_m10.py logs --window=120,170`.
  - Original states: `orig_states.py DIRS` (heuristic: proximity to veh0).
- **Caches (cloud, temporary):** /tmp/ad (original runs c2 r1 h1 g0 o2 = 134-168 s each; vl0 trace; Aurek runs vp*, vr*, vs*).
- **Next (exact):**
  1. **Why the idle player dies in Aurek.**
     - Aurek (ph2 log, seed 1, AK_LOG_HITS=2): Alliance soldiers who drove to 100005 and got out hit the player 15 times (7.5 / 10.5 a hit, the 0.3 bot modifier) and killed him.
     - The original (vl0 trace): Alliance raider 30d64 got out of Carrion 30d49 at 149,103 (4 m from the player) at about 33 s. It stood capturing 100005 (order 3f2 post 100005) until it vanished (died) at f2820 (47 s). The player's health went 133 -> 103 once, at about 37 s, then held to 181 s.
     - Next trace: who kills that raider in the original. gdb on the damage applier 089E1FDC (victim, attacker, amount), with objects 18955 (class 8010, 127,94) and 18956 (class 800f, 134,96) near the base as suspects. Then compare with Aurek's defenders at 100005.
  2. Then 0892CC00 (what clears +329).
  3. Then decide whether M10 can close: shares are in range; tickets and captures need runs where the player lives. Then the M10-coupled items (mounted capture).
