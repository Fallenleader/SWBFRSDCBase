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
- **Next:**
  1. The idle player dies in Aurek at the original's spot (vs1/vs2 by 89-100 s; ph1 with AK_LOG_HITS=2 survived to 3400 frames): find who hits him (AK_LOG_HITS victim = the player) and compare with the original (gdb: the player's health over time, its attackers).
  2. Then 0892CC00.
  3. Then decide whether M10 can close; then the M10-coupled items (the AT-AT post as an AI target, mounted capture).
