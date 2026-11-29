# Contract: the ground-vehicle AI pilot (speeder bikes, creatures) and the raider

Status key: **S** statically recovered, **O** observed live (harness original under gdb), **I** implemented in Aurek,
**L** locally verified against the original's decision values, **U** uncertain.
Evidence trace: `tools/harness/gdb/vehicle_lifecycle.py` (Boz Pity, `drive.py --planet 0 --program idle --spawn 0`, 10,800 and
5,000 frames). Analysis: `tools/harness/analysis/aurek_m10.py` (Aurek), `orig_states.py` (original).
Aurek code: `engine/app/play.c`, `pilot_0x420`, `pilot_post_draw`, the 0x420 block in `bot_drive`, `vehicles_push`, the raider
test in the vehicle search.

| # | Rule | Source | Status |
|---|---|---|---|
| 1 | Pilot node by tank_type (vehicle +204): speeder_bike 0xB391260C / creature_tank 0xE11220EA → 0x420; hover_tank 0x101B8A0D / track_tank 0x4523135E → 0x41F | 0895AD58, factory 0895B33C | S I |
| 2 | 0x420 hands over to 0x456 (state 3 → node 1110) | 0894F15C | S O |
| 3 | 0x456 states (0894F4F4, jump table 0x08ADA778): 1 drive; 2 out at once (089D1F3C); 3 give up: vehicle +232 \|= 0xC; the driver (vehicle +252) gets +200 bit 5 and +329 = 1 unless unit +16 bit 0 / +8; vehicle +212 = 1.0 s, +228 \|= 0x80 | 0894F4F4 L_0894F9D0 / L_0894F9EC | S O I |
| 4 | Update 0894F424: 0 → 1; in 1, once the move ends (child flags bit 3/4): vehicle +232 bit 3 → 3; else AnimTakeoff present (089D0B60, key 0x11145057) → 2; else → 3 | 0894F424 | S O I |
| 5 | The vehicle update counts +212 down (089D11E4); at ≤ 0 with +228 0x80: 089D1F3C (everyone out), clears 0x80 | 089D11E4 L_089D14FC | S O (60 frames, 11 of 11 trips) I |
| 6 | Post draw: posts that exist (+5, +64), not +192 bit 1, owner (+12) ≠ vehicle +12 are counted (n_all); of those, the ones without bit 0 are candidates; one drawn uniformly (game LCG D_08B25AC0, % count). The AT-AT's carried post has flags 0x5, so it's never a candidate | 0894F4F4 L_0894F564..L_0894F97C | S O (Empire → 100006 / 100007, Alliance → 100005 / 100006) I (bot RNG) |
| 7 | None: up to 5 tries of entry r % n_all of the any-owner capturable list (0894FB38), taken if d² > 400; else a move without a target | same, 0894FB38 | S I; U (n_all = 0: divu by 0) |
| 8 | Move 0x480: target = the nav graph point for the post (100005 → 152.2 1.5 106.8, 100006 → -14.1 3.4 172.8, 100007 → -106.3 2.4 33.7) | 0894483C, 0895E3A4 | O; Aurek: nearest nav node (100008 exact; 100005 6 m off) U |
| 9 | Arrival radius 5.0 (D_08AEDC54 → +112); state 2 ends at horizontal d² < 25 (and \|dy\| < 100), state 3 within 10 m | 08944F8C, 0895FBAC | S O (ends at 4.4-4.9 m) I L (Aurek 4.3-4.9 m) |
| 10 | Watchdog while moving: s += (\|d − d_prev\|/dt − s)·dt·0.5, end when s < 0.1; d is the 3-D distance to the target; s₀ = lo + (hi − lo)·0.25, lo = max(StallSpeed, 2), hi = max(CruisingSpeed, 10) | 08944E14, 08945930, 0895A6D0, 0894483C | S O (s₀ 11.5 Carrion, 7.75 track tanks; stalls at s 0.095-0.099) I L |
| 11 | Path follower: the closest point on the current leg, passed when the point is the leg's end (1e-6), steering at 5 m further along; asked speed s₀ | 08945410 (08835730), 0895A8A0 | S I; U (Aurek's throttle mapping speed·VelDamp/MaxAcc; turn slowdown) |
| 12 | Vehicles block each other: a head-on Carrion pair stopped 4.3 m apart at (-69, 100); later ones stalled behind the abandoned pair, then gave up | 089CB944 (group 4, mask all) | O I; U (equal push split) |
| 13 | Raiders take no vehicle: 08925E98 gives one only to units with +200 bit 5, +329 == 0, +224 == 999. +329 is cleared by 0892CC00 (not read) and at spawn | 08925E98 L_08925F70 | S O (no raider lost the flag in 5 runs) I |
| 14 | Track tanks (0x41F), walkers (0x423): not recovered; Aurek keeps its earlier driving | — | U |
