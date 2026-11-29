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
  1. **The walker pilot, continued.** Live field samples are in the contract's row 8. A quicker way to read 0x489 is a gdb log at its update 08951840 entry and at 089528F8 (state changes), with the sensor's target id and the walker's position, instead of reading the ~640 lines cold. Contract so far: docs/contracts/walker_pilot.md (0x423 and 0x457's state graph, recovered statically).
     - 0x489's layout and first two states are in the contract (row 7); read its update 08951840 from L_08951B6C on (states 3-7 per jump table 0x08ADA994), then 0x48A (08953304), 0x48B (08951840 / 08952410 / 08953C0C / 08954054), 08952CA0 (the order point) and 0895FEF8 (the sensor's target test).
     - Confirm the state graph live: extend walker_pilots.py to break on 089528F8 (node, new state) and log the AT-ST's position and target.
     - Then port it to Aurek's walkers (replacing the post-driving code for walkers not on rails), decision-check it, and run the 3-seed suite with AK_TEST_SPAWN=152.2,1.49,106.8,0,1.
  2. Then 0892CC00 (what clears +329), and the M10 close-out decision.
