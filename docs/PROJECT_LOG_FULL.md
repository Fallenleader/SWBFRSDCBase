# Star Wars Battlefront: Renegade Squadron → PS Vita
## Complete project log and handoff (state as of 2026-11-29, last commit `7b1404a`, 2026-11-24)

Written so that anyone, human or AI, can pick the project up exactly where it stands. It can also be used to write better
instructions for the next stage. It covers:
- what was built, and how;
- what was measured against the original game;
- what is proven ("hard facts");
- what is still uncertain;
- what the current logs show;
- what to do next.

Repository: `github.com/Fallenleader/SWBFRSDCBase`, branch **`ExperimentalRewrite`** (821 commits; first commit 2026-10-11).
Owner credit: **Fallenleader (aka N00bb1scu1t)**.

---

## 0. Read this first (60-second summary)

- **Two Vita ports exist in the same repo. Don't mix them up.**
  1. **The decompilation port (`src/game` + `platform/vita`, "SWBFRS").** The PSP executable was statically decompiled into C:
     14,760 functions, about 28.6 MB of C. That C is compiled natively for the Vita. It runs and plays matches on a real Vita,
     but at about **13 FPS**. The code keeps the PSP program's shape (MIPS-style locals, PSP data layout, one big lock), and its
     cost is spread over thousands of functions with no single hotspot. **This port is now frozen.** It serves as the
     *specification and test oracle*.
  2. **Aurek (`engine/`).** A new native engine written from scratch. It loads the original game files and reimplements the
     game's behaviour, read from the decompiled code and checked against the original running in a harness. On the Vita it runs
     at **a steady 60 FPS with 64 soldiers** (owner's hardware tests). **This is the active port.**
- **The current work is making Aurek *play* like the original.** In the owner's play test of 2026-11-22 the engine ran well,
  but they judged it "about 20% of the way to the original". The scope was then narrowed to one path: intro movies → main menu
  → customisation and loadouts → Instant Action → **Boz Pity Conquest** → match end. That path is to play nearly identically
  to the original before anything else is built.
- **Status of that path: about 82% overall** (Progress Report 4, 2026-11-23). All 15 milestones have had a pass. **M10, the
  AI soldiers, is the one still open.** All work since Report 4 has gone into M10.
- **Current blocker (M10):** Aurek's Alliance bots ride vehicles far more than the original's. They are aboard 55–67% of the
  time against 11–42%, and in squads 0–13% against 19–54%. So fewer soldiers fight on foot at posts, and match pacing (tickets,
  captures) varies too much between runs. The next step is to read the original's vehicle-AI exit rule (section 9).
- **The owner's standing rule for this scope:** no builds for the owner and no device tests until the Boz Pity path plays
  nearly identically. The last Vita build the owner tested was `462fb78` (2026-11-22).

---

## 1. Project goals and owner's rules (authoritative)

### 1.1 Goals, in priority order (set 2026-11-11, refined 2026-11-21/22)
1. **Independence from the PSP code.** Aurek must not include, link or depend on `src/game` or the old platform layer. This is
   enforced by `engine/tools/check_independence.sh`.
2. **Vita, smooth 30 FPS minimum, 64 bots.**
3. **Vita, as close to 60 FPS as possible.** Then lightweight PBR on the Vita, only if there is headroom: 60 FPS without PBR
   beats sub-30 FPS with it.
4. **Other devices:** 3DS (Old: 20 FPS, PSP controls; New: 30 FPS), Steam Deck, PC, PS4, PS5. Frostbite-style PBR, and
   optional ray tracing on PC/PS5.
5. **Full parity with the original**, including networking: the RS server protocol, hosting and a dedicated server. Then mod
   support.

### 1.2 Design decisions by the owner
- **Parity with the original, with one deliberate change: the camera.**
  - Infantry gets a modern over-the-shoulder third-person camera by default (`AK_CAM_STYLE=modern`). The original camera is an
    option (`classic`).
  - Vehicles always use the game's own cameras.
  - First person was built, then scrapped.
- **Twin-stick aiming** on every device with a right stick: left stick moves, right stick aims. Old 3DS uses the PSP's
  one-stick scheme; on New 3DS twin-stick is optional.
- **Button layout follows the PSP default**, with the sticks split:
  - CROSS fires; SQUARE fires the secondary.
  - R holds lock-on.
  - L tapped jumps; L held sprints.
  - d-pad UP gets in and out of vehicles.
  - CIRCLE rolls; TRIANGLE zooms.
  - SELECT switches map; START is left free so that Vita screenshots never change the level.
- **Deliberate non-original extras**, all opt-in or requested:
  - any head on any body within a faction (except CIS);
  - an HSV colour picker for colours 1 and 2;
  - a Vita trophy set mirroring the game's medals, plus a platinum. The date medals need a match won on those dates, offline;
  - optional auto-gunners on the AT-AT and turrets.
- **The renderer is the one area not copied from the PSP.** A new lightweight PBR renderer will be written later, keeping the
  original textures and how they are used. Everything else must match the original.

### 1.3 Working rules (keep following them)
- **Never guess.** Every rule, number, timing and AI decision is read from the decompiled code or Ghidra, then checked against
  the original running in the harness.
  - Anything not proven is tagged `[assumed]` in code comments and listed as **Uncertain**.
  - A behaviour proven identical on Boz Pity becomes a **hard fact** and can be applied everywhere it holds. For example,
    vehicle behaviour proven on Boz Pity can be applied to all vehicles of that class.
- **Every change gets four things:**
  1. A row in `docs/NATIVE_ENGINE.md`, before the heading `## Known issues (cleanup pass`.
  2. A note in `docs/PARITY_TASKS.md`, before the line `  - CTF traced (the rules above)`.
  3. A dated line at the end of `docs/BOZ_PITY_PLAN.md`.
  4. A run of `engine/tools/check_independence.sh`.
- **Commit and push.** Never commit `log.txt`. Push after every commit; retry once if the push fails.
- **Builds for the owner:**
  - compile with **every performance flag**;
  - always ship a refreshed `settings.txt`;
  - each build overwrites the previous one in `D:\SWBFRSDecomp\builds\Aurek\<Platform>` (Vita, 3DS, WiiU, GameCube, PS4, PS5,
    Windows, SteamDeck).
- **Vita3K is not trusted.** The Vita is validated on real hardware, through the logs.
- **Original game data is never committed.** It comes from the owner's UMD dump (ISO or extracted files).
- **Progress reports:** a PDF with percentages every 5 major milestones, listing hard facts and uncertainties by subject.
  Reports 1–4 are done. Report 5 is due when M10 closes plus the next milestones.
- **Prefer existing tools** over writing new ones.

---

## 2. Repository map

| Path | What it is |
|---|---|
| `src/game/` | **Generated** C of the whole PSP executable (`game_*.c`, `game.h`, `symbols.h`, `psp_sdk.h`, `rs_base.h`). Address-named functions (`func_08927F14`) and data (`D_08B1B779`). This is the spec. |
| `tools/dc/` | The decompiler that produced `src/game` (deterministic: the same EBOOT gives byte-identical output). |
| `platform/common/` | Old native platform layer for the decompiled game: firmware calls, threads, IO, audio mixer, GU recording (`gu_native.c`), harness hooks (`hle.c`, `game_patches.c`). |
| `platform/vita/` | **Old Vita port** of the decompiled game: GXM renderer, profiler (`prof.c`), its own `settings.txt` and LiveArea. |
| `platform/linux_test`, `build/linux64` | Linux builds of the decompiled game. `build/linux64/rs_linux64` **is "the original"** in the harness. |
| `engine/` | **Aurek**, the native engine, about 29,300 lines of C. |
| `engine/core` | Types, log, arenas, file access, math, jobs, settings (`ak_setting_int` etc.). |
| `engine/assets` | Loaders: Asura containers, RSCF, textures, level geometry, materials, models, skeletons, HCAN animation, PHEN collision, NAV1 navigation, ENTI entities, blueprints, sounds, GUI (UIMP pages). |
| `engine/world` | Entity storage and the spatial grid. |
| `engine/game` | Rules: conquest (`ak_conquest.c`), CTF, campaign scripts (`ak_script.c`), Galactic Conquest (`ak_gc*.c`), weapons, projectiles, vehicles (`ak_vehicle.c`), particles, characters. |
| `engine/app` | `play.c` (the match, **all AI**: bots, commander, squads, drivers), `frontend.c` (the game's own menus), `hud.c`, `viewer.c`, `gc_screen.c`. |
| `engine/render`, `engine/audio`, `engine/video` | Scene and draw lists; mixer front end; movie player (`ak_movie.c`). |
| `engine/platform/<dev>` | Per-device layers: `desktop` (GL 3.3 / Vulkan 1.3), **`vita`** (`plat_vita.c`, `gfx_gxm.c`, `movie_vita.c`, `settings.txt`), `3ds`, `gc`, `wiiu`, `ps4`, `ps5`, `null`. |
| `engine/tools` | `check_independence.sh`, `parity_assumed.sh` (lists `PARITY(...)` markers), `akinspect`. |
| `tools/harness/` | The side-by-side harness: `drive.py`, `compare_walk.py`, `fe_compare.py`, `boot_probe.py`, `screens.py`, `sas_*.py`, plus `gdb/*.py` scripts (section 5). |
| `tools/asura`, `tools/maya`, `tools/conversion_tool` (branch `ConversionTool`) | Asset tools; the PC media converter (WAV/MP4 for the Vita, DSP-ADPCM/THP for GameCube and 3DS). |
| `docs/` | `NATIVE_ENGINE.md` (plan and the progress log, 357 dated rows), `PARITY_TASKS.md` (2,764 lines: every behaviour, traced or open), `BOZ_PITY_PLAN.md` (the narrowed plan and its daily log), `HANDOFF.md` (the state of the decompilation port, 2026-11-11), `DECOMP.md`, `PLATFORM.md`, `REWRITE.md`, `MAPS.md`, `enti_types.md`, `how_to_mod_maps.md`. |

Other branches: `main` (the decompilation base), `ConversionTool`, plus experimental branches for 3DS, PS5 and PC. AIAgents
(neural bots) is paused.

---

## 3. History: what was done to port to the Vita, step by step

### 3.1 Phase A: static decompilation (October 2026, `main`)
- The decrypted `EBOOT.BIN` (ULUS10292 v1.02) was converted function by function into C by `tools/dc`:
  - all 14,760 functions;
  - jump tables become `switch`;
  - VFPU instructions become float math;
  - relocations become symbols.
- It compiles with zero errors for 32-bit targets. Linked alone, it needs exactly 224 PSP SDK functions plus 6 support symbols
  (`fpu_csr`, `vfpu_v`, `vfpu_cc`, `psp_k0`, `rs_scratchpad`, `rs_break`); see `docs/PLATFORM.md`.
- A Linux 32-bit harness ran the whole front end and Conquest matches (Endor, Hoth), including a "Vita-like" high-memory layout.
- **PS Vita build** (`platform/vita`, VitaSDK, VPK, first through vitaGL): it boots, runs the menus and plays matches.

### 3.2 Phase B: ExperimentalRewrite, the native platform for the decompiled game (to 2026-11-11)
- **All 226 firmware imports were replaced by native modules.** None is emulated:
  - files: `native_io.c`;
  - threads, semaphores and event flags: `native_thread.c`;
  - memory: `native_mem.c`;
  - kernel: `native_kernel.c`;
  - network: `net.c`, real sockets.
- **Vita GXM renderer** replacing vitaGL: state cache, per-pixel lighting option, FXAA, 960x544, frustum culling, optional
  batching.
- **Audio and video pre-converted per device:** WAV and MP4 on the Vita; DSP-ADPCM on the 3DS.
- **The result was still slow on the Vita:** median frame about 77 ms (about 13 FPS) on Hoth, at 444 MHz with the CapUnlocker
  4th core. The profile:
  - the main thread is the bottleneck;
  - update about 48%, scene/draw building about 40%;
  - no function above about 2% self time.
- **Conclusion (owner and second opinion):** the code was still "a PSP game upgraded". No single fix exists, so the engine had
  to be rewritten natively. `docs/HANDOFF.md` records this phase in full.

### 3.3 Phase C: Aurek, the native engine (2026-11-11 onwards)
The decompiled game became **read-only reference**. Aurek was written from scratch, per device. The highlights, in milestone
order (full detail in `docs/NATIVE_ENGINE.md`, Progress):

1. **1.0–1.2, level loading and viewer.**
   - Asura containers, geometry and textures are identical to `tools/asura` (Hoth: 25,347 triangles, 92/92 textures pixel for
     pixel).
   - GL and **Vita GXM** back ends.
   - **Vita test 1** (all 45 levels): steady 60 FPS with vsync, GPU wait 0, 1,000+ draws on Naboo.
2. **1.3, assets.** Models, skeletons, HCAN v5 animation (decoded from `func_08827220`), sky boxes, weighted (hero) meshes.
3. **1.4, world data.**
   - ENTI entities, PHEN collision and the NAV1 navigation graph.
   - The game's object collision: physics bodies as boxes from the model, triangle masks per body.
   - The swept box test (`088B3784`) read in full.
4. **1.5, soldiers and weapons.**
   - Blueprints: the BLUE chunks in `MISC/COMMON.ASR`, 577 objects.
   - Movement by animation root motion, gravity 10 m/s².
   - Jump, sprint, stamina, rolls, zoom.
   - Weapons and damage from the blueprints; personalisation colours.
5. **1.6, conquest.** Command posts, spawns, capture (5 m radius, rate cap 5/s), tickets and bleed, time limit.
6. **1.7, AI and effects.** Bots, the AI's sight and reaction, laser bolts drawn the game's way. **Vita: solid 60 FPS with 64
   soldiers.**
7. **1.8, vehicles and heroes.**
   - Ground vehicles, walkers (AT-ST, AT-AT with its path), flyers, the space AI (dogfight states), turrets.
   - Secondary weapons and lock-on; vehicle-carried command posts.
   - All **45 levels** play headless with 64 soldiers, without crashing.
   - Heroes and lightsabers.
8. **1.9, audio.** SDMX mixer, SDEV events, music (the level script's choice) and speech (narration, chatter).
9. **1.10 and 8.x, HUD and front end.**
   - The game's own menus: all 95 UIMP pages decoded and drawn from the original data.
   - Instant Action, team selection, spawn map, pause, options, customisation and personalisation, the profile in the game's own
     save format, game over.
10. **5.4, campaign and Galactic Conquest.**
    - The script runtime, cut-scenes, objectives.
    - **All 11 campaign missions run to their wins.**
    - GC rules, AI, map screen, save and resume.
11. **Platforms (2026-11-22).** Windows and Steam Deck (Vulkan 1.3), PS4 (GNM through PS4GL_GNM), PS5 (Vulkan on RADV), Wii U,
    GameCube (GX, runs in Dolphin and from SD2SP2), 3DS.
12. **Bug-test build (2026-11-22).** `AK_LOG` 0/1/2. The Vita and 3DS flags:
    - `-O3`, whole-program LTO (one partition), `-ffast-math -fno-finite-math-only`;
    - unrolling, vectorising, graphite loop work, IPA points-to and clones, modulo scheduling;
    - no stack protector or unwind tables, section anchors;
    - `-march=armv7-a+simd -mtune=cortex-a9 -mfpu=neon -mfloat-abi=hard -mthumb`.

### 3.4 The owner's Vita play test (2026-11-22, build `462fb78`) and the change of course
- **Verdict:** about 20% of the way to the original; not ready for bug fixing. The goal is the original's behaviour remade
  natively, not a reinvented game built on assumptions.
- **Fixed at once:**
  - Vita video-memory pool exhaustion after level changes: the bump allocator became first-fit with coalescing.
  - Boarding from beside a vehicle.
  - The front end on by default.
- **Still open from that test** (PARITY_TASKS §12):
  - 12.1 Space: ship controls need adjusting.
  - 12.2 Space: enemy ships can't be stolen.
  - 12.3 Space: ships can't dock in a hangar.
  - 12.4 Space: ship placement doesn't match the original.
  - 12.5 Enemy fire rate: a "hailstorm". Since largely fixed in M10 (the fire node).
  - 12.6 Physics issues, specifics to collect.
  - 12.7 Audio stutter.
  - 12.8 A thrown grenade shows the wrong model.
  - 12.9 Hoth: respawning at the AT-AT puts the player under the map.
  - 12.10 After death: no spawn choice, no stats. Since done with the front end.
  - 12.11 Lock-on: ignored by enemies in space, and works through walls.
- **New direction** (owner, 2026-11-22; `docs/BOZ_PITY_PLAN.md`): one path made nearly identical first. Hard facts then spread
  to the rest of the game.

### 3.5 Phase D: the Boz Pity plan (2026-11-22 to 2026-11-24)
Milestones and the latest percentages from Progress Report 4 (2026-11-23). "Done" is a judgement of how close each area plays
to the original on Boz Pity, not a count of code.

| # | Milestone | Status | Done |
|---|---|---|---|
| M1 | Intro movies (OPENING_LOGOS then REBELLION; CROSS skips the current one; MP_MSplashScreen) | complete | 100% |
| M2 | Main menu (all but Multiplayer; profile flows; options; controls; subtitles; autosave) | complete | 95% |
| M3 | Character customisation | complete | 90% |
| M4 | Loadouts (100 allowance, faction versions, set 0 of the profile) | complete | 90% |
| M5 | Instant Action → Boz Pity flow (team selection, spawn map, score board) | complete | 90% |
| M6 | Infantry movement (walk, sprint, roll, jumps within 0.11–0.32 m of the original) | complete | 85% |
| M7 | Weapons and damage (rates, raise, reload, damage 15, grenade fuse 3.0 s) | complete | 88% |
| M8 | Lock-on (timer, head switch, target score) | complete | 85% |
| M9 | Conquest rules (tickets 100/125, bleed 1 per 4 s, capture, 60 s total-loss timer) | complete | 93% |
| **M10** | **AI soldiers** | **open** | **75% at Report 4; work since then below** |
| M11 | Boz Pity vehicles (no fall-outs, AT-AT path within 0.7 m) | complete | 75% |
| M12 | Sound (key-ons matched, 3D pan law within 0.002) | complete | 80% |
| M13 | HUD and messages (countdown bar matched to the pixel) | complete | 88% |
| M14 | Match end (Victory/Defeat 5 s, score board 5…1, Changing Map) | complete | 90% |
| M15 | Side-by-side acceptance | passed with open items | 72% |
| | **Overall (Boz Pity scope)** | | **82%** |

The four report PDFs are in the cloud workspace (`/home/claude/Aurek_Report_3.pdf`, `_4.pdf`) and were sent to the owner.

---

## 4. Building and running

### 4.1 Prerequisites
- Your own decrypted `EBOOT.BIN`/`BOOT.BIN` (ULUS10292 v1.02) and the extracted disc tree (`PSP_GAME/...`) or `game.iso`.
  Nothing from the game is in the repo.
- Desktop: CMake, GCC/Clang, SDL2, GL 3.3 (Xvfb is fine for headless runs), FFmpeg dev headers (for the harness original).
- Vita: VitaSDK (the build used 2026-10-15) + vitaShaRK, SceShaccCgExt, taihen.
  - The device needs `ur0:data/libshacccg.suprx` once, so the shaders compile at first start. They are cached afterwards in
    `ux0:data/Aurek/shaders`.

### 4.2 Aurek
```
# desktop (development, headless tests)
cmake -S engine -B build/engine && cmake --build build/engine -j8
# Vita
cmake -S engine/platform/vita -B build/aurek_vita && cmake --build build/aurek_vita     # → aurek.vpk / eboot.bin
```
Vita data layout:
- Game files go in `ux0:data/Aurek/` (`game.iso` or `GAME/PSP_GAME/...`). If not found there, Aurek looks in
  `ux0:data/SWBFRS/`, where the earlier port keeps them.
- Converted music, voices and movies go in `ux0:data/SWBFRS/converted`. The PC ConversionTool's `Convert_Vita` script writes
  them.
- Settings: `ux0:data/Aurek/settings.txt` (template: `engine/platform/vita/settings.txt`).
- Log: `ux0:data/Aurek/log.txt`. `AK_LOG=2` logs everything; use 0 for frame-rate checks.

Owner's build drop: `D:\SWBFRSDecomp\builds\Aurek\Vita\`. Overwrite the old build and ship a refreshed `settings.txt`.

### 4.3 The original (harness reference)
```
make data EBOOT=/path/BOOT.BIN          # build/data.c (never committed)
make linux64 EBOOT=/path/BOOT.BIN       # build/linux64/rs_linux64 = "the original"
```

### 4.4 The standard Boz Pity test run (Aurek, headless)
Run from the folder that holds the game files (in the cloud workspace, `/home/claude/gd`):
```
SDL_AUDIODRIVER=dummy AK_DEBUG_BOTS=1 AK_DEBUG_COMMANDER=1 \
AK_LEVEL="CLASSIC BOZ_PITY" AK_PLAY=1 AK_FRONTEND=0 AK_PLAY_MENUS=1 AK_FE_KEYS2="X,X" AK_TEAM=2 \
AK_TEST_WARMUP=590 AK_SEED=<n> AK_SCREENSHOT=/tmp/s<n>.ppm AK_SCREENSHOT_FRAME=7000 \
  build/engine/aurek_viewer > run<n>.log 2>&1
```
- Three seeds in parallel take about 9 minutes and reach about 390–450 s of match time.
- `AK_TEAM=2` makes the player the **Empire** (`p->team = 1`), standing idle at its base. That matches the harness original's
  player.
- **Compare by match time, never by frame count.** An earlier analysis was wrong because it compared frame counts.
- Useful debug switches:
  - `AK_DEBUG_BOTS` (per-bot lines every 2 s: position, squad, goal, vehicle, want/bound vehicle, enemy);
  - `AK_DEBUG_COMMANDER` (plans every 12 s, with the tickets);
  - `AK_DEBUG_CAPTURES`, `AK_DEBUG_BOTVEH` (vehicle choices, now with the vehicle's name, team and position);
  - `AK_LOG_HITS=2`, `AK_DEBUG_SHOTS=2`, `AK_DEBUG_POSTS=2` (post links dump), `AK_DEBUG_LINKS`;
  - `AK_DEBUG_WEAPON_DEF`, `AK_DEBUG_WALKER_GUNS`, `AK_DEBUG_VEH`, `AK_DUMP_ENTI_TYPE=<t>`, `AK_DUMP_ENTI_ID=<id>`.

---

## 5. The harness: how the original is measured

- **`tools/harness/drive.py`** runs the original headless, in lock-step:
  - Typical use: `--planet 0 --program idle --spawn N --frames M --out DIR`.
  - Planet row 0 is Boz Pity.
  - `RS_DRIVE` mode writes `state.log` (`obj <id> <class> x y z ...` lines plus `pfr` frame markers) and `game.log`.
- **The original is deterministic per `--spawn`.** A gdb attach changes the timing.
- **AI logging:** `RS_AI_BOTS=1` / `RS_AI_BOTS_ALL=1` print `[BOT]` lines every 60 frames. The frame counter `f` starts at the
  match start (t = f/60). Fields:
  - `goal` (the unit order);
  - `id`, `team` (**2 Alliance, 3 Empire**), `pos` (game axes; y is down), `moved` (m/s), `alive`;
  - `obj`, `squad`, `order`, `post`, `slot`, `ctl`;
  - `fl` = unit `+0xC8` (bit 0x20 = "wants a vehicle");
  - `veh0` (the reserved or used vehicle; `3e7` = none), `busy` = `+0x149` (the raider byte), `sq2a`, `sq2c`.
- **`[BOT]` gotchas found this week:**
  - `alive` stays 1 for a **driver**.
  - `alive 0` means hidden: a passenger, or just after a death.
  - **Dead units vanish from the list.** They are not marked dead. A unit whose lines stop has died.
  - To tell on foot from aboard: compare the unit's position with its `veh0` object in `state.log`, at `pfr ≈ f + 1265`, within
    25 m.
- **gdb conventions:**
  - image base `B = 0x7fffdc000000`;
  - arguments in `$rdi/$rsi/$rdx/$rcx`;
  - the clock breakpoint is on `rs_patches_frame`;
  - the match starts around patches frame 1255–1265.
- **gdb scripts in `tools/harness/gdb/`:**

  | Script | Measures |
  |---|---|
  | `shots_by_caller.py`, `ai_shots_by_bot.py`, `ai_burst.py`, `ai_triggers.py` | AI firing |
  | `ai_commander.py`, `ai_priorities.py`, `commander_masks.py` | the commander |
  | `squad_orders.py` | squads and their orders |
  | `post_states.py` | live post owners (use this; the placed-record words do not track the owner) |
  | `raid_watch.py` | raids on far posts |
  | `vehicle_pilots.py` | the vehicle AI pilots |

- **Other harness logs:**
  - `RS_MOVE_LOG` (a hook on `08931BAC`, move messages);
  - `RS_DRIVE_PEEK`, `RS_DRIVE_BODYID`, `RS_DRIVE_SPAWNERS`, `RS_DRIVE_LIST=addr`;
  - `RS_SAS_LOG` (sound key-ons), `RS_PFX_LOG`, `RS_DRAW_LOG`, `RS_STATE_LOG`.
- **Original baselines on Boz Pity** (5 runs named c2, g0, h1, o2, r1; idle Imperial player at the base; 6.5 min):
  - tickets lost: Alliance 39–62, Empire 56–117 (of 100 / 125);
  - post owner changes 0–7;
  - first change at 87–300 s, or none.

  **The original varies as much from run to run as Aurek does.** Always compare ranges over 3 or more seeds.

---

## 6. Hard facts (proven: read in the code and matched live)

These are the facts the M10 work has relied on, with addresses so they can be re-checked. Earlier milestones' facts are in
`docs/NATIVE_ENGINE.md` and the four reports.

### 6.1 Map data: Boz Pity
- **Posts** (game axes x, z):

  | Post | Position | Notes |
  |---|---|---|
  | 100005 | (150.9, 102.3) | Empire base |
  | 100006 | (-15.1, 168.6) | |
  | 100007 | (-108.4, 34.9) | |
  | 100008 | (-255.8, -84.7) | |
  | 100009 | (-141.6, -34.7) | |
  | 200007 | — | The AT-AT's carried post. It can't be captured, only destroyed with the walker. |

- **Links:** 100005–100006, 100006–100007, 100007–100008, 100007–100009, 100009–100008.
- **Link record** (ENTI type 22): words 7–9 position, words 20/21 the two posts, 22 weight, 23 waypoint count, 24… the
  waypoints. For 100005–100006 the waypoints are (113.5, 118.7) and (48.9, 152.8).
- **Post object fields:** `+12` owner (2 Alliance, 3 Empire, 4 nobody), `+60` id, `+176` capturer, `+180` contest,
  `+184` progress, `+192` flags.
- **Starting vehicles** match one for one between the two games:
  - Carrion Spats at (-267,-90), (-259,-96), (-229,-44), (-135,-23), (-86,30), (100,106), (142,125);
  - AT-STs at (81,112) and (128,116);
  - the AT-AT at (132,114).

### 6.2 Rules
- Capture radius 5.0 (`BOOT.BIN 0x08ADE9F4`); capture rate cap 5.0 (`0x08AEF35C`).
- **Bleed** (`08987C80` / `08973E80` / `08973F18`): a side holding no more than half the posts, with more tickets than its post
  count, loses 1 ticket per 4 s. Matches Aurek.
- All posts held by one side starts a 60 s real-time countdown with the "Game over in N seconds" bar. A recapture resets it.

### 6.3 The AI commander (one per side, re-plans every 12 s)
- **`08928170` builds the masks:**
  - `+72` targets = posts linked to its own posts, minus its own;
  - `+73` front = its own posts linked to an enemy post;
  - `+74` own.
  - It skips posts with `+5 == 0`, `+64 == 0`, or `+192` bit 2 set (the AT-AT's carried post).
- **`089279D4` gives orders only for target and front posts:** 0x3F2 (`08926478`) and 0x3F5 (`089266D4`).
- Squads go by weight / (sent + 1), the nearest free squad first.
- Boz Pity scores: Alliance target 3.6, Empire target 9.0, fronts 0.45. Reproduced exactly.
- **A squad sent along a link walks the link's waypoints and stops at the far waypoint.** It does not walk into the post.
- **Raiders:**
  - When an AI gets out of a vehicle, `+329` is set (`0894B2C4` / `0894F4F4` via `089D1F3C`).
  - `0892745C` gives that unit's squad 0x3F2 to the nearest post its side does not hold (`08926DF0(pos, 1)`), with no distance
    limit.
- **The player hunt (0x3F0):**
  - `0892774C` counts the units that `089E3BD4` calls human (enemy count `+172`, the last one's id `+164`).
  - `08927F14` is true when that count is 1 and the byte `0x08B1B779` is set.
  - The commander then keeps its **last squad** out of the post draw (`08927DF4`) and gives it 0x3F0 on the player
    (`089263D8`: `+76 = 1008`, `+60` the id, `+42 = 1`, `+80 = 999`).
  - The "post 200035" seen in the logs **is the harness's idle Imperial player** (unit 30d63, team 3, standing at 100005's
    approach point). It is not a post.
  - Measured: one Alliance squad per run walks from 100006 at the player and dies 29–69 m short of him.

### 6.4 Soldiers' nodes
- 0x3E8 (vtable `0x08AF8780`) → default child 1002 / 0x3EA, stand-and-fight (vtable `0x08AF8898`, fire node `0893F2F8`).
- 0x8035 → 1001 (move); 0x8037 → 1003 (vehicle).
- **Fire rhythm:**
  - The fire node pauses 2 s, then 6 s between bursts (2 s on elite).
  - Bursts: 2–3 shots for rifles, 1 for pistols, shotguns and launchers; 8 s held for flamethrowers and chainguns.
  - Burst weapons fire 0.1 s apart.
  - A teammate within 0.5 m of the line of fire blocks the burst.

### 6.5 Vehicles and the AI
- **A soldier wants a vehicle** when its spawner's roll passes: `random % 100 < spawner +0xEC`, 100 by default. The flag is
  unit `+0xC8` bit 5.
- **The vehicle search** (`089269AC`, partly read):
  - It skips class 0x801E (turrets and the AT-AT), and vehicles without `+228` bit 5.
  - It needs `vfunc+232(veh, unit) >= vfunc+236(veh)`, a seat check.
  - It takes the **nearest** candidate (squared distance against 1e30). It caps at 250 m only when the byte `0x08C29324` is set.
  - It tests a vehicle property, hash `0xBEEB1A1C` (4 = none), against the side's team.
  - Both sides use each other's Carrion Spats.
- **At spawn, 40–68% of the original's Alliance find no vehicle**, because all are reserved, and stop wanting one. Squad
  members on foot are of two kinds only: `+0xC8` bit 5 clear and `+0x149` = 0, or bit 5 set and `+0x149` = 1 (raiders).
- **Runners** go 63–437 m to their vehicle at about 8.5 m/s. Near enemies they keep moving 67–89% of the time.
  - They die on the way, for example to the Carrion at the Empire base, and another soldier reserves it 1–9 s later.
    **Aurek shows the same loop.** An earlier claim that the original's runners survive was wrong: dead units vanish from the
    log.
- **Driver exits:**
  - Original Alliance drivers get out after 12–82 s aboard.
  - 13 of 22 got out by a post their side held (100006 / 100007), most 26–31 m from it, after standing still 6–12 s.
  - The rest got out at the Empire's 100005, within 9 m, to capture it.
- **Vehicle AI pilot** (`08957080`, a0 = pilot, a1 = vehicle):
  - The Carrion uses node 0x420 → 0x456 → move 0x480 to a post's approach point.
  - Approach points: 100005 (152.2, 106.8), 100006 (-14.1, 172.8), 100007 (-106.3, 33.7), 100008 (-257.6, -84.9), 100009
    (-140.1, -37.1).
  - The T4B uses 0x41F; the AT-ST uses 0x423.

### 6.6 The AT-AT
- The head (`0x801E`, unit 30d46) fires with nobody aboard. Its trigger:
  - range 60 m, cos 0.9763 (12.5°);
  - burst 2.34375 s, pause 4.6875 × U(0.9, 1.1).
- The head's AI is the soldiers' fight node 0x457, with the 55 m soldier sensor.
- Its physics body stays at its spawn (132.2, 114.1) and blocks no soldier. Aurek's walker no longer pushes the player.

---

## 7. What the current logs show (M10 status as of the last session)

| Measure (Boz Pity, ~6.5–7.5 min) | Original (5 runs) | Aurek before 09cd5bb | Aurek after the hunt (09cd5bb) | After raider squads (16758d2) |
|---|---|---|---|---|
| Alliance tickets lost | 39–62 | 18–37 | 30 / 44 / 33 | 45 / 22 / 18 |
| Empire tickets lost | 56–117 | 24–34 | 85 / 66 / 98 | 95 / 69 / 41 |
| 100006 first changes hands | rarely, 87–300 s or never | 92–122 s | 203–317 s | — |
| Alliance aboard a vehicle (after 120 s) | 11–42% | — | 67% | 55–67% |
| Alliance bound for a vehicle | 6–49% | — | 27% | 27–48% |
| Alliance in squads on foot | 19–54% | — | 0% | 0–13% |

Reading of the logs:
1. **The hunt port moved the Empire's losses into the original's range** and keeps 100006 held longer, as in the original.
2. **The remaining structural gap is how long bots stay aboard.** Aurek's drivers get out only at a post their side doesn't
   hold, or when stuck, so some ride for 120–290 s. The original's drivers park at held posts and get out.
   - A guessed rule was tried: park within 30 m of a held goal post, get out after 9 s (`AK_DRIVER_PARK_EXIT=1`).
   - With it: aboard 68 / 56 / 45%, squads 10 / 13 / 5%, tickets lost Alliance 13 (seed 2) / 47, Empire 28 / 110. No clear
     gain, so it is **left off by default** (the code stays behind the flag).
3. **Run-to-run variance is large in both games.** No conclusion should rest on fewer than 3 seeds.
4. Deaths in the first 180 s (Alliance):

   | | On foot | Vehicle reserved or aboard |
   |---|---|---|
   | Original | 13–22 | 2–8 |
   | Aurek | 4–6 | bound 4–15, aboard 0–1 |

   Aurek's Alliance has too few soldiers on foot, so it dies differently.

Aurek code added this week:
- in `engine/app/play.c`:
  - the hunt (`AK_HUNT_SQUAD=1`; `cmdr[t].hunt_sq`);
  - raiders in squads (`AK_RAIDER_SQUADS=1`);
  - the park-and-exit trial (`AK_DRIVER_PARK_EXIT=0`, field `park_t`);
  - the vehicle name, team and position in the `AK_DEBUG_BOTVEH` line;
- in `engine/assets/entity.c`: the `AK_DUMP_ENTI_ID` dump.

---

## 8. Uncertain list (not proven; don't build on these as facts)

**AI / M10**
- The byte `0x08B1B779` (the hunt's enable). Assumed set in single player, because every single-player run hunted.
- Which squad is "last" in Aurek's numbering. The highest-numbered squad with a living leader is used.
- The 0x3F0 re-send rule. Assumed every 2.5 s, like the 0x3F2 rule (2.5 s / 3 m).
- Which pass puts a raider into a squad (`08926220` skips bit 5; not read).
- The vehicle pilot's real exit rule: node 0x420 / 0x456 children, not read.
- The driver's post draw: currently uniform over posts other than the nearest; the 0x420 node's own draw is not read.
- `089269AC`: `+228` bit 5, the seat vfuncs `+232` / `+236`, the property `0xBEEB1A1C` (which pass picks the vehicle).
- The seat test `089269AC` overall; mounted capture (the rider's position); the unit vfunc `+168` test.
- The squadless raider's walk; Aurek's exits standing in for `0894B2C4` / `0894F4F4`.
- Re-formed squads' order reset; the link move ending at the last waypoint.
- The AT-AT head's sensor cone and score; the AT-AT's start clock (Aurek's is about 6 s late); the 40 m trigger's use; the Hoth
  walkers' guns.
- Whether the original lets the Alliance take an empty AT-ST. Only Aurek's did, once it was left open.
- The type of the vehicle at (-229, -44) (Aurek: a T4B tank; original class 801d).

**Earlier milestones** (from the reports)
- The 11× faster countdown when nobody on the other side is alive, and the "instant defeat" after a full capture: read in the
  code, not yet seen in play.
- The no-post drain's condition (spawner units against living soldiers).
- The soldier's aim pitch at rest (the grenade lands 4.1 m short on Boz Pity's slope).
- The player's capture rate (0.5/s measured, against Aurek's 1.0).
- The AT-AT leg collision.
- The equipment prompt's radius; the post glyph in the team lines; Changing Map on black; the end music; the command post hum's
  condition; bot footsteps; the player's slowdown by the AT-AT's legs.
- Auto team selection's side rule; 4 customisation and 3 kit details (listed in PARITY_TASKS).
- On the Vita: the MP4 movie path through sceAvPlayer (`movie_vita.c`) has **not run on hardware**. Its NV12 plane layout is
  unconfirmed.

---

## 9. Next steps (in order)

1. **Read the vehicle AI pilot's exit.** Node 0x420 / 0x456 and their children, from `08957080`.
   - Find when a ground-vehicle AI dismounts at a post its side holds: the 6–12 s standing, the distance.
   - Use gdb on the harness original with `vehicle_pilots.py` as a base.
   - Port it, replacing the off-by-default `AK_DRIVER_PARK_EXIT` guess.
2. **Read the 0x420 node's post draw** and replace `AK_DRIVER_RANDOM_POST`'s uniform pick.
3. **Finish `089269AC`:** `+228` bit 5 and the seat vfuncs. That should reproduce the original's "found nothing" rate at spawn
   (40–68%), and with it the squad share.
4. **Re-measure 3–6 seeds** against the baselines (section 7). Close M10 when aboard, squads, tickets and captures sit inside
   the original's ranges.
5. **Write Progress Report 5** (PDF, percentages, hard facts and uncertainties by subject).
6. **Then the open items** (section 8): the AT-AT legs, the equipment prompt, the glyphs, the music, the hum, footsteps.
7. **Then the first owner build** of the Boz Pity path on the Vita. Rebuild with every flag, refresh `settings.txt`, drop it in
   `D:\SWBFRSDecomp\builds\Aurek\Vita`.
   - Have the owner confirm: the MP4 movies, frame rate, audio stutter (12.7) and the rest of PARITY §12.
8. **Spread the hard facts to other maps.** Then performance (Stage 2/3) and the space items 12.1–12.4.

---

## 10. Notes for whoever writes the next instructions

- **Scope one subsystem per session and name its measurable exit.** For example: "Alliance aboard share within 11–42% over
  4 seeds." Open-ended "make it identical" prompts produced too many small experiments.
- **Say "read X, then port it", not "make it behave like the original".** Where a guessed rule was tried (`AK_DRIVER_PARK_EXIT`,
  three earlier reverts on the AT-AT head), it cost a 9-minute test cycle for no gain. Reading the code first was always faster.
- **Insist on 3+ seeds and on match time.** Both games vary widely; one run is noise.
- **Keep the harness quirks in mind:** dead units vanish from `[BOT]`; drivers stay "alive 1"; the placed-record words don't
  track post owners; `[BOT] f` is match-relative; `pfr ≈ f + 1265`.
- **Analysis scripts** used this week lived in the cloud workspace's `/tmp/ad` (`sq.py`, `osq.py`, `cls.py`, `bm.py`, `abm.py`,
  `vd.py`, `hp.py`). That folder is temporary. If they are wanted long-term, they should move into `tools/harness/analysis/`.
  They:
  - classify on-foot / bound / aboard / squad for both games;
  - list vehicle choice distances;
  - give run durations and endings.
- **Performance work is deliberately paused** until parity is reached on the Boz Pity path. Aurek already holds 60 FPS on the
  Vita in the level viewer and in 64-soldier matches (owner tests, 2026-11-12/13). Re-test after the AI and HUD changes before
  assuming that still holds.
- **For a second opinion:** the open question from `docs/HANDOFF.md` was settled in favour of the native rewrite (Aurek). The
  decompiled port remains valuable only as the oracle. Keep the independence check green.

---

## 11. Commit trail (newest first, Boz Pity M10)
- `7b1404a` driver exits measured; the park-and-exit rule behind `AK_DRIVER_PARK_EXIT` (off)
- `d547313` docs: bound runners re-measured; the gap is time aboard
- `16758d2` raiders join squads; vehicle use measured against the original
- `09cd5bb` the player hunt (0x3F0) read and ported; ENTI dump by id
- `e04732d` AI drivers go to a random post (pilot node 0x420 read live); squadless raiders walk onto the nearest enemy post
- before that: `4bd7d71`, `d82d58a`, `1eed040`, `f41df9e`, `efe67fe`, `a3bc845`, `0cb921e`, `febd7ac`, `32f5add`, `d05a7e9`,
  `5b35522`, `12ff759`, `c3e78b4`, `76dca7c`, `82710ce`, `c9e5b7d`, `2bd035f`, `5878d63`, `1171a4b`, `080e50f`, `5f673ec`,
  `ae94680`, `ffce6d6`, `aa696d4` (the M10 chain: AT-AT guns, link waypoints, commander, squads, raids)
- 54 commits in all are tagged M10. `git log --oneline` gives the rest.

*End of log.*
