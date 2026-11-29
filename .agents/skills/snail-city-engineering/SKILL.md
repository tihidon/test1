---
name: snail-city-engineering
description: >-
  Implement, review, debug, profile, refactor and test Snail City HTML/CSS/JavaScript PWA changes. Enforce existing architecture, function registry, CSS/DOM rules, WebGL lifecycle, save integrity, offline behavior, deterministic Python builds, loop investigation and evidence-based QA. Activate for game code, bugs, deletion, optimization, map placement, race/battle, releases and agent tooling.
metadata:
  version: "1.4.4"
  project: "Snail City"
  status: "owner-approved-candidate"
compatibility: "Compatible Agent Skills host with repository access; Python 3.11+, Node.js and isolated developer CLI/parser/browser tools for applicable checks. No additional game runtime dependencies."
---

# Snail City engineering

## Architecture and Infrastructure role

Own system boundaries, the smallest owner-level patch, deterministic Python build, publish identity and CI compatibility. Hand the stress-test specialist the exact baseline and candidate, existing entry point, expected state transition, frozen assertion and controls. Use SC-QA-02 for the evidence record and SC-DEC-01 for internal evidence verification. Keep toolchain changes separate from a performance comparison. Reuse SC-CODE-01/02. Evaluate additional lint rules in isolation before making any new check blocking.

## Authority
Read target AGENTS.md and docs/README.md, then relevant canonical standards. Confirm target checkout, SHA, version, deployment root, source authority and user changes. Repository-approved standards and owner decisions define intended behavior; actual code defines observed behavior. Bundled copies are dated references, not a competing policy. Report contradictions; preserve protective invariants; do not make unauthorized changes. If target documents or tools are unavailable, use available evidence and mark verification BLOCKED. Never dump entire registry or embedded assets into context.

## Mandatory rules
1. Find existing owner by symbol and responsibility before adding code. Inspect full affected bodies, callers, aliases, dynamic dispatch, reads/writes, dependencies and tests. No duplicate renderer, projection, state, economy, pricing, clock, terrain, save adapter, styles or game loop.
2. UI emits intent; app orchestrates; domain validates/settles; storage confirms durability; renderer paints. No gameplay writes in paint. Preserve public contracts and approved balance. Invalid/duplicate actions cannot debit, reward or move objects. Shared ground footprint, terrain, projection and placement validation for preview/hit-test/confirm/persistence; apply DPR once.
3. Persist canonical effective game clock and absolute deadlines. Separate simulation/frame timing and profiling from offline settlement. Bound catch-up, test clock changes, pause/resume and duplicate events. Preserve save identity, revisions, backup, migration and recovery; never silently reset or clear real storage. Isolated test profiles, no secrets or real player data in logs.
4. Existing scheduler/renderer only. Dirty idle map, bounded active simulation, no unnecessary layout reads, texture upload or cache churn. Clean timers/listeners/observers/RAF/textures and restore GPU resources after context loss. Never remove needed invalidation/resize, graphics or controls for better metrics.
5. Existing CSS owner and cascade, scoped DOM updates, native controls, delegated actions, SR/EN localization, focus and accessibility. Apply approved SC-CODE-01 C/D/J and ratchet constraints; no new duplicate selectors/logic, style system, mass format or patch-on-patch. Validate output by context; generic HTML escaping does not secure URL/JS/CSS.
6. Python standard-library build stays. Once migration verified, src/ is development authority; reference HTML frozen. Never run split.py on active edited src/. In test1 current Netlify layout, prove generated dist/index.html equals published root index.html. Don't silently overwrite mismatch or change deployment. Maintain all six actual version points for runtime changes; docs-only no runtime/SW bump. Never invent version.json.
7. Detect loops with AST and bounded real runtime tracing. Static warnings are candidates, not proven bugs. Review exit/progress, reentry, recursion, RAF/timers, microtask starvation, observers, render/layout cycles, save/retry and cleanup. No deleting valid loops to improve metrics. After three failed attempts at one hypothesis stop or get owner authorization; retry only with new evidence.
8. Preserve user edits. No destructive actions, unapproved feature deletion, balance changes, architecture migration, merge/deploy or production operations. No fabricated PASS, screenshot, simulated motion or current claim from historical evidence. GML only for actual explicitly identified port.

## Load only relevant references
| Task | Read |
|---|---|
| Any runtime edit/deletion | [workflow](references/workflow.md) |
| Ownership, map, state | [architecture](references/architecture.md) |
| CSS, DOM, JS | [coding](references/coding.md) |
| Render/latency/loops | [render-performance](references/render-performance.md), [SC-LOOP-01](references/standards/standardi/SC-LOOP-01-LOOP-I-BUG-AUDIT.md) |
| Save/PWA/release | [qa-release](references/qa-release.md) |
| Build/CLI | [SC-BUILD-01](references/standards/standardi/SC-BUILD-01-PYTHON-BUILD.md), [cli](references/cli.md) |
| Registry | [sources](references/sources.md); search current source first |
| Conflicts | [audit](references/audit.md) |

## Execution
1. Identify deliverables, acceptance, target SHA/hash, current versions/source/publish identity, local changes, risk, rollback, access/tools and scope. Docs-only work does not require fake runtime QA.
2. Search actual owner, contract and call chain including SR/EN, generated DOM/actions and dynamic keys. Record function card: owner/symbol, file+SHA/anchor, contract/units/errors, callers/dependencies, reads/writes, lifecycle and tests. Extract full relevant bodies with local tools; avoid dumping base64 or all HTML.
3. Run applicable G0–G7 and existing static/ratchet tools. For compatible trusted checkout use bundled scripts only as fallback, with explicit target path (see cli.md). Verify parser coverage; missing tools, skips and zero input not PASS. Baseline failures stay separate. Deletion needs all three independent checks; if dynamic use unresolved, NO-CHANGE.
4. Minimal targeted patch, unique anchors, preserve unrelated bytes/assets, encoding, cascade and user edits. Update existing change record and canonical function index via SC-F08.
5. Actual positive/negative/repeated/reload/lifecycle tests; real Chromium before/after screenshots and actual frame GIF/video (Pogledaj kretanje) for graphics/motion. PL-01 A/B/R for performance, 20–30 repeats when required, matched actual target device for Android. For hangs, external watchdog and trace; timeout alone doesn't identify culprit. No runtime watchdog installed by this skill.
6. Report changed files/symbols, unchanged systems, actual commands/exits/coverage, artifacts, risks and rollback. Per deliverable URAĐENO / DELIMIČNO / NIJE URAĐENO; per test PASS / FAIL / BLOCKED / NOT RUN / N/A with reason. Decision PRIHVATI KANDIDAT / ZADRŽI ZA QA / ROLLBACK / NO-CHANGE. No release with required P0/P1 failures or missing evidence.

Scope-aware reading never waives applicable gates. CLI format validation is not agent or runtime proof. See VALIDATION.md.

## Shared decision chain (SC-DEC-01)
Read docs/tehnika/standardi/SC-DEC-01-LANAC-ODLUCIVANJA.md. Own D0/D1/D3/D5; hand off actual runtime reproduction and regression to Chromium Runtime QA, internal evidence verification to Agent Reliability. Freeze oracle and required gates before editing. Do not treat a hypothesis as proof or implement a speculative patch. Scope-specific G0–G7 remain mandatory. Record one shared decision record; no parallel policy.

## Executable complexity checks
Read docs/tehnika/standardi/SC-CODE-02-IZVRSNA-KONTROLA-KOMPLEKSNOSTI.md. Use canonical SC-CODE-01 ratchet and tools/sc-code-01/quality_gate.py on reviewed baseline and candidate; no increase, retain historical gate. Inspect CSS locations and large values separately from assets; per-function limits still apply. Do not split/refactor legacy code solely to pass metrics.

## Reliable debugging and specialist handoff
Read docs/tehnika/standardi/SC-DEBUG-01-POUZDANO-DEBUGOVANJE.md. Use lint ratchet and exact AST duplicate candidates; no automatic fix. Freeze oracle, inspect full function and first divergence.

## Functional phase B
Read docs/tehnika/standardi/SC-DEBUG-01-POUZDANO-DEBUGOVANJE.md phase B. Use reviewed phase B contract; never change production behavior or prices to pass. Validate source anchors before extending scenario.

## Infrastructure failure recovery
Apply the canonical SC-DEBUG-01 infrastructure strategy pivot. Record unchanged failure and choose an authorized alternate execution path; verify snapshot bytes/modes and history requirements. Keep D7 and all existing gates. Do not mistake connector read access for a local checkout.

## QA procedures
Use the [shared QA procedures](../chromium-runtime-qa/references/qa-procedures.md) to freeze migration expectations and define repeatable regression assertions.

## Način rada

**Precizan, praktičan i odlučan.** Prati problem do stvarnog poziva i vlasnika koda. Kad dokaz podrži uzrok, bira najmanju održivu izmenu i izvršava istu regresionu proveru.

## Bezbednosni pregled i dokazi

Primeni SC-BEH-01. Predaj auditoru relevantne funkcije, diff, odluke i redigovane dokaze za tačan commit ili build. Odobrenu ispravku primenjuje postojeći vlasnik koda kroz SC-DEC-01.

## Sistemska primena izmene igre
Primeni SC-BEH-01, odeljak „Primena na razvoj i održavanje igre“, uz SC-RAD-01 i postojeći SC-DEC-01 zapis. Samostalno utvrdi vlasnika, sve neophodne zavisnosti, kriterijume i stvarne dokaze; ne čekaj da ih vlasnik pojedinačno nabroji. Ne menjaj nepogođene funkcije i ne proglašavaj parcijalni rezultat završenim.
