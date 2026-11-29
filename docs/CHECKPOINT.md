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
  1. **The walker pilot.**
     - The AT-ST pilot is node 0x423 (08951020; update 08951054; set-state 089510EC with jump tables 0x08ADA934 / 0x08ADA964; children 1111 = 0x457 and 1163 = 0x48B, +116 from D_08AEDCA8).
     - In state 3 it runs the fight node 0x457, whose moves are 0x489 / 0x48A / 0x48B. Recover them, then the soldier sensor's target choice, as used by an AT-ST.
     - Port it to Aurek for walkers (AK_VEH_WALKER, not placed on rails) and replace the post-driving code for them.
     - Evidence: tools/harness/gdb/walker_pilots.py (/tmp/walker_pilots.log: node chain every 60 frames; for 0x489, words 8-14 hold 20, 25 and a target point).
     - Damage trace: tools/harness/gdb/damage_log.py (/tmp/damage_log.log, /tmp/ad/dm0).
  2. Then re-check the idle player's survival and the 3-seed suite (the player died in Aurek at 89-100 s; the original's never in 72-168 s).
  3. Then 0892CC00 (what clears +329), and the M10 close-out decision.
