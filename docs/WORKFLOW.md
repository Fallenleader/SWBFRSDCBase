# Aurek — Renegade Squadron behavior recovery and native engine completion

## 1. Objective and scope

Continue the existing Aurek engine in `SWBFRSDCBase`, branch `ExperimentalRewrite`. The supplied `PROJECT_LOG_FULL.md` records the baseline at commit `7b1404a`; inspect the actual current branch and working tree before proceeding, and retain any newer verified work. Do not reset, restart, or overwrite existing changes.

Aurek is the permanent native engine. The frozen PSP-derived port is a read-only behavioral specification and verification oracle, not a production dependency. Do not resume optimization of that port, migrate Aurek back to it, or create another engine.

The long-term objective is a faithful, extensible native Renegade Squadron implementation that can later support mods and the owner's ultimate legacy Battlefront project. The immediate objective is to finish the existing Boz Pity parity scope: opening movies, main menu, customization/loadouts, Instant Action, team/spawn selection, Boz Pity Conquest gameplay, and match completion. Finish this path before expanding gameplay scope. Do not import mechanics or content from other Battlefront games.

The current bottleneck is the efficiency and accuracy of behavior recovery, not the number of comparisons performed. Replace the open-ended compare-adjust-repeat loop with source-derived subsystem reconstruction, targeted decision-level tests, and bounded integration verification. Preserve the existing engine and verified functionality. A correct implementation must follow the original game's actual rules, not merely produce plausible aggregate statistics.

## 2. Authoritative constraints

- `engine/` is the active native game/engine. It must not include, link, or depend on `src/game/`, the PSP execution runtime, or the old platform layer in production. Keep `engine/tools/check_independence.sh` passing. The frozen code may be inspected and used by offline tooling only.
- No guest CPU execution, static recompilation, pseudo-emulation, or PSP hardware recreation in Aurek. Express recovered behavior through native C, native state, explicit algorithms, and native platform interfaces. Human-readable naming and matching the original source organization are secondary to fidelity and correctness.
- Preserve the original game mechanics, timing, data-driven behavior, AI, animation, physics, collision, weapons, rules, menus, audio, progression and eventual networking. Only the explicitly authorized differences below are exempt from parity.
- Preserve the modern over-the-shoulder infantry camera as default (`AK_CAM_STYLE=modern`) and classic as an option. Vehicle cameras follow the original. Do not restore first-person mode.
- Preserve twin-stick input on devices with a right stick; Old 3DS uses the PSP single-stick scheme, and New 3DS twin-stick is optional. Preserve CROSS fire, SQUARE secondary, R hold lock-on, L tap jump/hold sprint, d-pad UP enter/exit vehicles, CIRCLE roll, TRIANGLE zoom, SELECT map, START left free for Vita screenshots.
- Preserve authorized extras: within-faction head/body combinations except CIS, HSV color pickers, the Vita medal-based trophies plus platinum and offline date-medal win conditions, and optional auto-gunners for the AT-AT and turrets. Separate these from original-parity tests; do not silently enable extras that alter the reference behavior.
- Original game data comes from the owner's UMD dump (ISO or extracted tree). Never commit original game data, executable-derived private captures, or `log.txt`. Preserve the current data loading and conversion workflows.
- Preserve existing platform backends. Vita: smooth 30 FPS minimum, as close to 60 FPS as possible, with 64 bots as specified by the owner. Old 3DS: 20 FPS target; New 3DS: 30 FPS target. Preserve the existing Windows, Steam Deck, PS4, PS5, Wii U and GameCube work; their current completeness and unlisted performance targets must not be assumed. The existing documentation sometimes describes 64 soldiers rather than 64 bots; report actual player/bot/total counts when testing, rather than treating those as automatically equivalent.
- Performance optimization is deliberately deferred until the Boz Pity path reaches parity, except for correctness-related resource or synchronization fixes and avoiding obvious regressions during new work. Earlier 60 FPS hardware results are historical, not proof of current performance.
- Preserve the native renderer. Lightweight Vita PBR is later work, only with measured headroom; 60 FPS without PBR is preferred to sub-30 FPS with it. Frostbite-style PBR and optional PC/PS5 ray tracing remain future goals. Do not replace the current renderer now.
- Original RS networking protocol, hosting, dedicated server and then mod support remain eventual goals. Keep the existing architectural separation so they can be implemented later, but do not interrupt current parity work to design networking, generic mod frameworks, or a legacy content platform. AIAgents remains paused; do not substitute neural AI for the original AI in parity work.
- Use Ghidra and existing tools. Prefer existing harness scripts and analysis tools over developing unnecessary infrastructure. Vita3K is only supplementary evidence, never physical hardware proof.
- No owner builds or device-test requests until the Boz Pity path is nearly identical and the offline acceptance gate in this prompt is satisfied. Continue independent offline work if an external dependency blocks one task.

## 3. Source of truth and evidence rules

Review `PROJECT_LOG_FULL.md`, `docs/NATIVE_ENGINE.md`, `docs/PARITY_TASKS.md`, `docs/BOZ_PITY_PLAN.md`, existing source, current Git history and relevant existing harness artifacts. Use the reports as historical records, not as proof that a feature is now correct. Do not reread thousands of lines of unchanged logs every session; use indexed searches and targeted sections.

Use original executable disassembly and data, the frozen decompiled code (`src/game/`), and original runtime observations together. The Linux harness executable `build/linux64/rs_linux64` is the existing native execution of the PSP-derived code; it is not literally the PSP hardware. It is a valuable oracle but can contain decompiler, platform or instrumentation discrepancies. Resolve conflicts against original instructions/data and, when needed and available, an offline PSP reference environment. Do not automatically promote a harness artifact to an original-game rule.

For each recovered behavior, record the supporting executable addresses, field/data sources, the relevant control-flow branches, observed side effects and validation evidence. Use compact records linked to code, not lengthy prose. Distinguish statically recovered, observed, implemented, locally verified, integration-verified and uncertain. `[assumed]` markers and the existing Uncertain lists must remain accurate. An address citation alone does not establish that a rule is correct.

Do not infer a general rule from an observed duration, position, firing rate or aggregate statistic when the original decision code is available. Resolve the actual predicate, its input state, timer units, data-driven values and side effects. An observed value is a test expectation, not automatically a constant to hardcode.

Do not fabricate missing algorithms, class IDs, offsets, virtual functions, defaults, asset layouts, RNG behavior or SDK interfaces. If evidence is incomplete, record exactly what is missing and pursue the next independent task. Keep experimental guesses out of production defaults. No new tuning knobs that exist solely to make aggregate statistics resemble the original.

A hard fact proven on Boz Pity may be reused on other maps only where the same original implementation, configuration and preconditions apply. Verify that condition before generalizing; a shared vehicle class does not prove all instances have identical blueprint, script or AI settings.

## 4. Mandatory implementation workflow: recover, port, verify

For each subsystem, use a bounded work package with a named entry point, dependencies, acceptance conditions and expected output. Work at the level of a coherent behavior group, not one isolated function at a time.

### A. Recover the complete behavioral contract first

Locate the original entry points, callers, callees, vtables, state nodes, message handlers, data tables, initialization/reset paths, and all relevant branches. Trace indirect calls where necessary. Recover the complete relevant transition graph and the ownership/lifetime of its data.

For each state or decision, identify:

- inputs and required preconditions;
- state and event transitions, their ordering and timing;
- exact predicates, thresholds, units and data sources;
- random draws, selection order, weights and tie-breaking;
- outputs, side effects, failure/cleanup paths and interactions with neighboring systems.

Use Ghidra and the existing generated C together; check actual instructions when inferred types or control flow are ambiguous. Batch related source extraction and instrumentation. Prefer one targeted trace capturing all missing fields and decisions over repeated full-game runs that expose one field at a time.

Create a small contract table or machine-readable record with address references and validation status. Do not spend a full session documenting instead of implementing once evidence is sufficient.

### B. Reconstruct the subsystem natively

Map the contract onto Aurek's native structures and engine interfaces. Preserve actual decision ordering and semantics without copying guest memory layouts, instruction sequences or original hardware constraints. Reuse verified code. Repair interacting assumptions together when they are demonstrably part of the same causal chain.

Aurek must remain an engine capable of using data from multiple maps, classes, blueprints and game modes. Do not encode Boz Pity coordinates, specific post IDs, Alliance-only fixes, seed-specific outcomes or hardcoded match timelines into shared gameplay logic merely to pass the current scenario. Game-specific data belongs in the relevant loaded data/configuration or verified rules; engine code should express the underlying mechanism. Do not over-engineer a future mod API before parity.

### C. Verify at the decision boundary before running matches

Use short deterministic tests and focused traces to compare original decisions with Aurek decisions under equivalent inputs. Test timer boundaries, ordering, state transitions, invalidation, cleanup, failure paths and side effects. Verify the test actually exercises the recovered branch.

Where practical, capture the original function's input state, relevant lookup results and output/event, then replay a normalized fixture through Aurek's native decision routine. Record RNG inputs or controlled draws only when supported by the original contract; do not force the production RNG or expect identical whole matches simply because a seed number is equal.

Use the existing harness and GDB scripts first. Prefer extracting testable native decision logic and feeding it fixtures over building another game simulator. If a decision cannot be exercised safely in isolation, use a short scenario starting from a verified state, or instrument the natural decision boundary. Do not manufacture invalid save states or bypass dependencies merely to get a test result.

For a discrepancy, locate the first diverging input, predicate or transition. Correct that cause. Do not adjust an unrelated probability or timer to compensate for a downstream difference.

### D. Run integration comparisons at the right time

Only run expensive multi-seed full-match comparisons after the coherent implementation batch passes targeted checks. Full-match verification remains necessary, but it is an integration gate, not an optimization search algorithm.

Do not run a full three-seed match suite after changing one constant, adding a log field, or making a change that cannot affect the relevant outcome. Do not continue repeating the same test with no new implementation or evidence. If a suite fails, use the trace to identify the first relevant causal divergence and return to source analysis before another suite.

## 5. Immediate work package: close M10 (AI soldiers)

Inspect current code and history first. The last handoff identifies excessive vehicle occupancy and insufficient on-foot squad participation as the main unresolved structural discrepancy. Keep the existing verified hunt/commander/fire-node work; do not reopen it without new evidence.

The current starting points are `engine/app/play.c`, `engine/game/ak_vehicle.c`, relevant native world/asset code, and the original routines listed below. Verify which portions have already been recovered in any newer commit.

### Recover the vehicle lifecycle as one coherent behavior group

1. Begin at `08957080`, the vehicle pilot, and recover node `0x420`, its `0x456` branch and relevant children, including the `0x480` movement path where applicable. Resolve the actual post-selection and exit decisions. Inspect the state entry/update/exit handlers, vtable calls, messages, timers, stop/arrival tests, ownership checks and all relevant branch outcomes. Determine the exact rule for dismounting at a friendly post and at a hostile post; observed 6–12 s stops and 26–31 m distances are not established constants.
2. Recover how the original selects a vehicle driver's destination from eligible posts, including filtering, weighting, RNG, ordering and fallback. Replace the current uniform-post approximation (`AK_DRIVER_RANDOM_POST`) with the verified rule. Do not add a different guessed distribution.
3. Complete the vehicle-search routine `089269AC`: recover `+228` bit 5, the seat vfuncs at `+232`/`+236`, the property hash `0xBEEB1A1C`, the unit vfunc `+168` where relevant, candidate ownership/availability, distance limitations, reservation and failure semantics. Verify the actual path that clears the wants-vehicle bit at spawn, and reservation lifetime on death, boarding and release. Do not invent a target reservation-failure probability.
4. Recover the exit/raider transitions through `0894B2C4` and `0894F4F4` via `089D1F3C`, the raid order path `0892745C`/`08926DF0`, and the actual squad-formation pass that accepts raiders (including the unresolved relationship to `08926220`). Verify re-formed squad order/reset behavior, including any link-waypoint or order interactions that this group actually depends on.
5. Resolve any remaining directly coupled M10 uncertainty, such as mounted capture, vehicle theft eligibility, squadless raider movement, or the disputed vehicle class at (-229, -44), if the recovered lifecycle depends on it. Do not wander into space AI or unrelated milestones during this work package.

Recover the whole causal chain before changing the production behavior. Implement the verified lifecycle together, removing or superseding the guessed `AK_DRIVER_PARK_EXIT` rule (currently disabled). Preserve earlier verified work. Do not enable that experiment to obtain favorable statistics.

Use `tools/harness/gdb/vehicle_pilots.py` and existing commander/squad/raid scripts as starting points. Capture transition events, vehicle and soldier identities, reservation/seat status, active node, post and ownership, movement and timer state, and dismount reason as needed. Avoid logging every field of every bot at every tick by default; target the decision boundaries.

### Required focused checks

Create or extend tests driven by the recovered contract for vehicle search with no eligible seats, competing reservations, reservation release, destination selection, arrival/stopping, dismount at held or hostile posts, death while bound/aboard, raider reassignment and squad re-entry. The expected outcomes must come from original branches or validated traces, not from this prompt's list of scenarios. Test actual reachable cases and relevant negative cases. If exact outcomes remain unknown, do not label the test verified.

### M10 integration gate

After the decision tests pass, run the existing Boz Pity scenario with matched configuration, idle Imperial player at base and comparable time windows. Use at least three seeds; use the existing five original baseline runs and additional reference runs only when necessary. A 3–6 seed suite is the normal integration budget per coherent change. Do not treat every seed as a required bit-identical trajectory.

The documented original reference ranges include:

| Metric | Original reference | Latest documented Aurek gap |
|---|---:|---:|
| Alliance aboard after 120 s | 11–42% | 55–67% |
| Alliance bound for vehicles | 6–49% | 27–48% |
| Alliance in squads on foot | 19–54% | 0–13% |
| Alliance tickets lost | 39–62 | 45 / 22 / 18 |
| Empire tickets lost | 56–117 | 95 / 69 / 41 |
| Original driver time aboard | 12–82 s observed | some 120–290 s |

The handoff also records 0–7 post ownership changes, first change at 87–300 s or none, and differences in early death distributions. Verify the original metric definitions, sampling windows and run durations before comparing. These are finite-sample observations, not universal design limits. The acceptance goal is to bring the systematic divergences in occupancy, squad participation, dismounts, tickets, captures and deaths into behavior consistent with the reference. Use those ranges as the current integration targets, not hardcoded gameplay constraints or a reason to cherry-pick seeds. An outlier alone does not justify changing verified code; a persistent discrepancy requires investigation. Do not mark M10 complete merely because some aggregate values fall in range if the underlying decisions are wrong or unverified.

Record the recovered contract, decision test results, per-seed integration results, remaining uncertainty and the explicit reason M10 is or is not closed. If unresolved, identify the next specific original function/branch or missing observation. Do not restart the statistical tuning loop.

## 6. Harness correctness and efficient testing

Preserve and use `tools/harness/drive.py`, `fe_compare.py`, `compare_walk.py`, existing GDB and other scripts, and the Aurek headless runner. Verify their availability and paths; cloud temporary directories are not durable.

The handoff documents several critical comparison rules:

- Match by **match-relative time**, not raw frame count. Original `[BOT] f` begins at match start (time `f/60` in the documented harness); align other streams using the actual match-start marker. The historical `pfr ≈ f + 1265` is an approximate alignment aid, not a universal offset.
- Original team IDs are 2 Alliance, 3 Empire; Aurek uses its own representation. Normalize teams and axes explicitly. The standard Aurek scenario uses `AK_TEAM=2` for the idle Imperial player.
- `alive=1` includes a driver. `alive=0` can indicate a hidden passenger or the period just after death. Dead units disappear from the list. Do not classify all `alive=1` as foot soldiers or all `alive=0` as deaths. Use actual seat state where available; the documented proximity-to-vehicle classification is a heuristic and must be labeled as such.
- Use live post owners (`post_states.py` or equivalent), not placed-record fields. The object previously labeled post 200035 is the idle Imperial player, not a command post.
- The original harness is deterministic per `--spawn` under the documented conditions; GDB attachment can alter timing. Log instrumentation mode and do not silently mix incompatible baseline runs.
- Match initial conditions, settings, rules, AI count, player behavior, difficulty, time window and observation definitions. For matches that end early, report end times, outcomes and common observation windows; do not silently treat shorter runs as equivalent longer runs.

### Cache reference data and reduce session usage

Recover existing useful analysis scripts from `/tmp/ad` (`sq.py`, `osq.py`, `cls.py`, `bm.py`, `abm.py`, `vd.py`, `hp.py`) if available, and consolidate reusable analysis under `tools/harness/analysis/` as appropriate. If they are missing, recreate only the necessary functionality, using the existing log formats and verified definitions. Keep private raw captures out of Git.

Cache normalized reference traces, fixtures and aggregate metrics locally. Key them by original executable/data identity, scenario/settings, script/instrumentation version, spawn/seed and observation window. Reuse valid cached original runs across Aurek revisions; invalidate only when the reference inputs or measurement definitions change. Store Aurek results by source revision and configuration so failed experiments are not accidentally rerun or compared against stale output.

Use incremental compilation and bounded parallel runs when resources allow. Summarize logs through scripts: report event counts, first divergent transition, representative samples, ranges and relevant failures. Do not feed entire multi-megabyte logs into conversational context when a compact extract is sufficient. Keep raw evidence locally for drill-down.

Test hierarchy:

1. Static source recovery and contract review.
2. Focused function/decision/transition fixtures and short traces.
3. Short subsystem scenarios and regression tests.
4. Multi-seed full-match integration at coherent milestones.
5. Consolidated end-to-end Boz Pity acceptance, then owner hardware testing.

Escalate only when a lower layer cannot establish the needed behavior or has passed. Never pretend that a lower layer alone proves the entire game works.

## 7. Beyond M10: close the remaining Boz Pity gaps

Read the existing Uncertain lists and earlier milestones before treating them as complete. Report 4's 82% estimate is historical and subjective; M15 was passed with open items and other milestones have incomplete percentages. Closing M10 alone does not make the entire path complete.

After M10, use the same contract-first workflow for the remaining high-impact gaps within the existing Boz Pity scope, in coherent dependency groups. The handoff identifies player capture rate, grenade aim/trajectory on slopes, AT-AT leg collision and player interaction, no-post drain and full-capture/end conditions, equipment prompt, post glyphs, Changing Map presentation, end music, post hum, footsteps, and remaining customization/kit details. Check the current task list for any already-resolved items. Prioritize gameplay correctness before cosmetic cleanup, without discarding the latter from final acceptance.

Validate the actual complete user path, not just the headless `AK_FRONTEND=0` shortcut: opening movies and skip behavior; profile/main menu; customization and loadouts; Instant Action; team/spawn selection; live match with human movement, weapons, lock-on, vehicles, death and respawn; command posts, tickets, win/loss and scoreboard; audio, HUD, save behavior and authorized camera/control differences. Use existing harness scripts and reference data. Include both sides and relevant representative human inputs, not only the idle-player AI scenario. Compare classic camera where needed for original visual/input parity and validate modern separately as an intended difference.

Do not use an unresolved feature's previously assigned percentage as permission to ignore it. Do not demand identical pixels or camera behavior for intentional renderer and camera changes. Define meaningful invariants and document those exceptions.

Prepare the next PDF progress report in the established format and cadence (every five major milestones; Report 5 is next, with M10 closure and the next relevant milestones per existing plan). Retain hard facts and uncertainties by subject. Base percentages on explicit acceptance checks and disclose their basis; do not fabricate precision or advance a percentage solely because code was added. Keep verified, incomplete and hardware-unverified items separate.

## 8. Owner build gate and subsequent work

Do not deliver a Vita build or request physical tests until the current Boz Pity path passes the source/decision and end-to-end offline gates and remaining exceptions are clearly identified. Do not mark an unknown gameplay defect as a cosmetic exception to bypass this gate. Hardware-only questions may remain explicitly unverified until this first consolidated test.

When ready, build the existing native Vita application with all applicable verified safe performance flags; preserve required original arithmetic and synchronization semantics rather than enabling unsafe options indiscriminately. Refresh `settings.txt` and deliver through the existing path `D:\SWBFRSDecomp\builds\Aurek\Vita`, replacing the previous build as the owner specified. Use the actual documented platform output conventions; do not import another project's archive/delete policy. Verify build identity and record the revision and configuration.

Provide one consolidated test procedure covering the complete Boz Pity path, the corrected vehicle/infantry AI behavior, menus, MP4 movie playback and NV12 output, audio stutter, input/camera, respawn and end-of-match behavior, and sustained frame pacing with the required soldier/bot count. Collect `ux0:data/Aurek/log.txt` and targeted observations; use `AK_LOG=0` for representative performance and diagnostic levels only where needed. Do not claim current hardware performance, shader/movie correctness or system stability until measured on the new build.

After the owner validates this path, extend proven contracts to the rest of Renegade Squadron, verifying applicability to each class/mode/data variant rather than restarting black-box comparisons on every map. Preserve all existing content and implementations, including 45-level support and 11 campaign missions, but distinguish headless load/win success from gameplay parity. Address the documented space controls, ship theft, docking, placement, lock-on, Hoth respawn, physics, audio and other unresolved defects using the same method. Follow the existing priority plan for further performance and platform validation, then networking and mod support. Do not prematurely expand the project into the ultimate legacy game before Renegade Squadron is a reliable reference implementation.

## 9. Session execution, documentation and version control

Work continuously through complete dependency groups while meaningful work is available. Start each session with the current unresolved contract and relevant code, not a full project re-analysis or another generic plan. Use the source inventory, existing evidence and cached fixtures as durable memory.

Keep the owner's existing documentation obligations. For each coherent change/commit, update:

1. `docs/NATIVE_ENGINE.md`: row before `## Known issues (cleanup pass`.
2. `docs/PARITY_TASKS.md`: note before `  - CTF traced (the rules above)`.
3. `docs/BOZ_PITY_PLAN.md`: dated line at the end.
4. Run `engine/tools/check_independence.sh`.

Keep entries concise and link to supporting original addresses, tests and results. Record reverted experiments and their reasons so they are not repeated. Maintain a short current-work checkpoint containing the next original address/node, what has been recovered, unresolved fields, modified files, test commands and results, cache locations and exact next action. Update it before context resets or when stopping on an external blocker. Do not reproduce the entire historical log in every session.

Commit coherent, verified changes and push after each commit to the existing project branch, as the owner requires. Retry a failed push once and report persistent failure. Never commit private original data or `log.txt`. Do not force-push, rewrite history or overwrite unrelated working-tree changes. Do not generate dozens of speculative commits merely to track test experiments. Keep diagnostic experiments clearly separate from confirmed production changes.

Continue automatically between work packages if their acceptance conditions are satisfied and relevant work remains. Do not stop after extracting one function, passing one fixture, or writing a summary. Equally, do not execute an unbounded repeated test loop. A failed comparison requires a new causal hypothesis supported by source or a discriminating trace before another expensive run. If the tools or session budget prevent further work, checkpoint the exact next step rather than claiming completion. Ask the owner only for genuine external dependencies, consequential decisions not covered by existing rules, or the authorized consolidated hardware validation.

## 10. Begin execution now

First verify the current branch, independence check, current M10 code and test artifacts. Identify exactly which portions of the vehicle lifecycle contract remain unrecovered. Then read and reconstruct the pilot nodes from `08957080`, the destination/exit decisions, `089269AC` reservation/seat behavior, and the relevant raider/squad transitions as a coherent group. Reuse the existing harness to obtain focused missing evidence. Implement only recovered behavior, verify at the decision boundary, and run the bounded multi-seed suite after the batch is ready.

The immediate result should be a correctly reconstructed vehicle lifecycle and a demonstrably reduced or resolved M10 discrepancy, or a precise evidence-backed blocker identifying the next original branch to recover. Continue to the remaining Boz Pity acceptance work when M10 is closed. Do not return to the previous pattern of guessing a rule, running entire matches, changing a number, and repeating.
