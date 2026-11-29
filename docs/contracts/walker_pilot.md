# Contract: the walker AI pilot (AT-ST) — recovery in progress

Status key as in vehicle_pilot.md: S statically recovered, O observed live, I implemented, U uncertain.

| # | Rule | Source | Status |
|---|---|---|---|
| 1 | The AT-ST's pilot runs node 0x423 (ctor 08951020, vtable 0x08AF9028: update +40 08951054, set-state +48 089510EC; jump tables 0x08ADA934 / 0x08ADA964). Its children are 1111 = 0x457 and 1163 = 0x48B (+116 from D_08AEDCA8, target from the object list D_08C2C31C by the message's id at +4) | 08951020..08951334 | S O (walker_pilots.py: 0x423 state 3 → 0x457) |
| 2 | 0x457 (ctor 0895264C, vtable 0x08AF90A0: update +40 089526EC, +44 08952848, set-state 089528F8 with jump tables 0x08ADAAD4 (leave) / 0x08ADAAEC (enter)); +28 state, +32 time in the state (+= dt) | 089526EC | S |
| 3 | Enter states: 1 → child 1162 (0x48A); 2 → child 1161 (0x489), +36 = 1; 3 → 08952CA0 (a point) then child 1163 (0x48B) with 089540F4 (its target; fails → node flags \|= 0x8); 4 → node flags \|= 0x10. Leaving 3 calls 089601D4(sensor, D_08AEDCF0) and sets order +108 = 999 | 089528F8 | S |
| 4 | Update by state: 0 → 1. In 1: an order (089528DC(node) +108 ≠ 999) → 3; else the pilot's sensor (089577A8 → 0895FEF8) has a target → 2. In 2: an order → 3; no sensor target → 1; the child gone, failed (bit 4) or done (bit 3) → 1. In 3: the child done (bit 3) → 1; failed (bit 4) → 1 | 089526EC, jump table 0x08ADAA84 = {0:L_089527A0, 1:L_0895273C, 2:L_089527AC, 3:L_08952824} | S (branch targets from the table; to confirm live) |
| 5 | Observed (Boz Pity): AT-ST 30d4a under 0x423 → 0x457 → 0x489 → 0x48B, walking from (81, 112) toward 100006; its 0x489 holds 20.0, 25.0 and a point at words 8-14 | walker_pilots.py | O; U (field meaning) |
| 6 | Not yet read: 0x48A (08953304 and its vtable), 0x489 (08951414: an attack move with 20 / 25 - probably distances), 0x48B (08951840, 08952410, 08953C0C, 08954054), 08952CA0, 0895FEF8, the order field +108's writers | — | U |
| 7 | 0x489 (ctor 08951414, vtable 0x08AF9068: +20 089514C8 builds the triggers (the AT-AT head's 60 m / 12.5 deg / burst, already ported for the head), +24 08951694, +36 08951724, +40 update 08951840 (~640 lines), +44 0895201C). Fields: +28 state (8 states, jump table 0x08ADA994), +32 / +36 the two distances seen live as 20 / 25, +44 / +56 / +76 three points, +72 a timer, +88 / +92. Jump table: 0 L_089519E4, 1 L_08951A68, 2 L_08951B6C, 3 L_08951BF0, 4 L_08951C28, 5 L_08951E38, 6-7 L_08951878. State 0 compares the walker's distance to +44 with +32 (branch to state 1 or 2 - which way is still to confirm); state 1 adds dt to +72 and runs the move 0x48B (1163) | 08951414, 08951840 | S (partial) |

