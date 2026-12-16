---
description: "Task list for spec 028 — Esame della settimana finale"
---

# Tasks: Esame della settimana finale

**Input**: Design documents from `specs/028-final-week-exam/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/ui.md, quickstart.md

**Tests**: richiesti (CLAUDE.md + SC-002 + quickstart.md): nuovi `tests/final_unit.mjs` (Node) e `tests/final_test.py` (Playwright); aggiornato `tests/pwa_test.py`; tutti gli altri test devono restare verdi.

**Organization**: fasi per user story in ordine di priorità: US1 fare l'esame finale (P1), US2 risultato per fonte (P2), US3 evidenza nella settimana finale (P3).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: parallelizzabile (file diversi, nessuna dipendenza da task incompiuti)
- **[Story]**: US1 esame finale · US2 risultato per fonte · US3 evidenza e piano

## Regole comuni

- Interfaccia in italiano; domande in inglese; target ≥ 44 px, nessuno scroll orizzontale a 360 px, temi chiaro e scuro.
- Nessuna chiave nuova in `localStorage`; `PDEF`, `parseProg()` e `format` invariati (FR-014).
- Nel codice le domande si identificano sempre per `id`.

---

## Phase 1: Setup

- [X] T001 Create `public/final.js` as an ES module exporting `SRC` and `CAP` per contracts/ui.md §1 and data-model.md "Fonte" (codes `r`, `w`, `u`, `o`; caps 0.4 and 0.3), plus an empty `composeFinal()` stub that returns `[]`

---

## Phase 2: Foundational (blocking)

**Purpose**: la composizione pura, base di tutte le storie.

- [X] T002 Write `tests/final_unit.mjs` (Node, no dependencies, seeded `rnd` like a mulberry32) importing `../public/final.js` and reading `public/bank.json`: 100 compositions on random progress (random `saa_q` states, random `saa_wrong` of 0–120 ids incl. unknown ids, random `saa_topic`) asserting the data-model.md "Validazioni" (65 distinct ids, 20/17/15/13 per domain, every id in the bank, every item has a source, ripasso ≤ 8/7/6/5); plus cases: empty progress → all `u`; ≥ 26 review ids well spread → ≥ 23 items with `r` (SC-001); review ordered by lowest `c/n` first (FR-005); a weak topic (n ≥ 10, < 70%) and a weak task supply `w` items (research R3); a question both in review and weak counted once as `r`; same seed → same output. Run it and confirm it fails on the stub
- [X] T003 Implement `composeFinal({bank, qs, wrong, topics, mix, rnd})` in `public/final.js` per research R2 and R3 (per-domain caps with `Math.round`, unused places cascade to the next source, `o` = least seen first, task stats computed from `qs` like `taskStats()` in `public/app.js`, final shuffle with `rnd`); `node tests/final_unit.mjs` → OK

**Checkpoint**: composizione provata; si può collegare all'app.

---

## Phase 3: User Story 1 — Fare l'esame finale mirato (Priority: P1) 🎯 MVP

**Goal**: dalla home un tocco avvia 65 domande scelte dalle quattro fonti, con lo stesso comportamento dell'esame completo.

**Independent Test**: quickstart.md scenari 2, 3, 4.

- [X] T004 [US1] In `public/index.html` add the button `#goFinal` "Esame finale" (disabled) in the `.row` of the "Esame completo" card, next to `#goExam` and `#goSprint`, and the one-line description of contracts/ui.md §2 in the card text
- [X] T005 [US1] In `public/app.js` import `composeFinal` from `./final.js`; add `startFinal()`: if `loadExam()` behave like `startExam()` (resume card + message, FR-011), else call `composeFinal` with `B`, `qState()`, `wrongIds()`, `saa_topic`, `MIX` and `build(ids,"exam",null,"final")` passing the sources; wire `$("goFinal").onclick` and enable it in `guideSetup()` with the other start buttons
- [X] T006 [US1] In `public/app.js` support kind `"final"` per data-model.md "Esame finale in corso": `build()` stores `src` on each new item and restores it from `saved.items[].s`, keeps `saved.k==="final"` (unknown → `"exam"`), duration `EXAM_MS`; `saveExam()` writes `s` (data-model.md `items[].s`); `loadExam()` accepts `s` only if absent or one of the four codes; `#sub` "· esame finale"; `resumeCard()` title "Esame finale in corso" and button "Riprendi esame finale" (contracts/ui.md §3). The source is never shown during the exam (FR-006)
- [X] T007 [US1] Write `tests/final_test.py` (Playwright, mobile viewport like `tests/exam_test.py`) for quickstart.md scenarios 2–4: seeded progress (30 ids in `saa_wrong`, one topic at 50% on 20 answers) → tap `#goFinal` → 65 questions, timer starts at 130:00, no source text in the question view; `saa_exam.k === "final"` with 65 `s` values and 20/17/15/13 per domain; reload mid-exam → resume card "Esame finale in corso" → resume at same question with sources intact; with a sprint in progress `#goFinal` shows the resume message instead of starting

**Checkpoint**: MVP utilizzabile dal telefono.

---

## Phase 4: User Story 2 — Capire cosa è migliorato dopo la consegna (Priority: P2)

**Goal**: risultato per fonte, storico "Finale", prontezza che conta il finale.

**Independent Test**: quickstart.md scenario 5.

- [X] T008 [US2] In `public/index.html` add the empty container `<div class="tw" id="srcs"></div>` after `#bars` in `#res`
- [X] T009 [US2] In `public/app.js` `finish()`: for `S.kind==="final"` render `#srcs` per contracts/ui.md §4 (title "Da dove venivano le domande", one `.bar` per present source in order r, w, u, o with `SRC[x]`, `giuste/totale · %`; note "Tutte mai viste: nessun progresso da cui partire." when all are `u`), empty it otherwise; history entry `m: "Finale"` (data-model.md "Voce di storico")
- [X] T010 [US2] In `public/app.js` `ready()`: the averages "ultimi 3 esami" and "ultime 3 simulazioni" and `lastEx` accept `r.m==="Esame"||r.m==="Finale"` (research R5)
- [X] T011 [US2] Extend `tests/final_test.py` with scenario 5: answer a known set (right on some `r` items, wrong on others), hand in → `#srcs` rows sum to 65 with the expected `r` count; `saa_hist[0].m === "Finale"`; `saa_wrong` updated per spec 018 (a wrong answer enters, a right sure answer increments `r`); readiness panel counts the attempt among exams

**Checkpoint**: US1 e US2 funzionano insieme.

---

## Phase 5: User Story 3 — Trovarlo al momento giusto (Priority: P3)

**Goal**: evidenza del pulsante e voce del piano nella settimana finale.

**Independent Test**: quickstart.md scenario 6.

- [X] T012 [US3] In `public/app.js` `home()`/`ready()`: with a saved date and `0 ≤ left ≤ 7`, `#goFinal` gets class `pri` and `#goExam` loses it, otherwise the opposite (contracts/ui.md §2); with `3 ≤ left ≤ 7` the plan item that proposes the full exam becomes "Esame finale (65 domande mirate)" with `data-act="final"` (contracts/ui.md §5, research R6); the delegated plan handler calls `startFinal()` for `final`
- [X] T013 [US3] Extend `tests/final_test.py` with scenario 6: date in 5 days → `#goFinal.pri`, `#goExam` not `pri`, a `[data-act="final"]` in `#rdPlan` that starts the final exam; date in 20 days and no date → no `pri` on `#goFinal`, no `[data-act="final"]`

---

## Phase 6: Polish & Cross-Cutting

- [X] T014 [P] In `public/sw.js` add `./final.js` to `SHELL` and set `VERSION` to `"saa-v9"` with its comment; update `tests/pwa_test.py` to expect `final.js` in the shell
- [X] T015 [P] Extend `tests/final_test.py` with scenario 7: 360 px, light and dark theme, home and result view → no horizontal scroll, `#goFinal` ≥ 44 px high; run `tests/smoke_test.py`
- [X] T016 [P] Write `docs/specs/028-final-week-exam.md` (short spec in the style of the other `docs/specs/`), update `docs/SPEC.md` (Esame finale mode, sources, quotas, `saa_exam` fields) and `CLAUDE.md` (`public/final.js`, `tests/final_unit.mjs`, `tests/final_test.py` in Struttura and Comandi and in "Prima di consegnare")
- [X] T017 Run the full suite of CLAUDE.md "Prima di consegnare" plus `node tests/final_unit.mjs` and `tests/final_test.py` (server on 8791, `.venv/Scripts/python`); fix regressions; `python3 tools/validate.py` → OK without WARN
- [X] T018 Manual check on a phone-size viewport: one full Esame finale with hand-in; then commit on `feature/final-week-exam` and ask the user "merge su main e push?"

---

## Phase 7: User Story 4 — Domini al posto degli argomenti (aggiunta 2026-12-16)

**Goal**: piano senza argomenti e con un esame sempre presente; scheda Domini che si spunta da sola (spec.md US4, FR-010, FR-015, FR-016).

- [X] T019 [US4] In `public/app.js` `ready()`: remove the plan items lesson, task, lab and topic practice; the exam item is always present (`final` for 0–7 days, also in the last 2 days; full exam before); `DOM_PASS` and `domRows()` render the "Domini" card `#rdDom` with `data-act="dom:N"`, handled by starting a practice on that domain
- [X] T020 [US4] Update `tests/plan_test.py` (no topic items, exam always present, domain card, domain practice), `tests/tasks_test.py` (no task item in the plan) and `tests/final_test.py` (final exam 1 day before, domain 4 ticked alone)
- [X] T021 Update `docs/SPEC.md` and `docs/specs/028-final-week-exam.md`; full suite green; commit and ask the user "merge su main e push?"

## Dependencies & Execution Order

- T001 → T002 → T003 (test before implementation) → US1.
- **US1** (T004–T007) needs Phase 2. T004 and T005 touch different files but T005 wires `#goFinal`, so run T004 first.
- **US2** (T008–T011) needs US1 (an exam in `kind: "final"` to hand in).
- **US3** (T012–T013) needs T005 (`startFinal()`); independent from US2.
- Polish after the stories; T014, T015, T016 in parallel.

### Parallel opportunities

- T008 (`index.html`) with T010 (`ready()` in `app.js`, different function from T009 but same file: run sequentially if editing by hand).
- US2 and US3 can proceed in parallel after US1.
- T014, T015, T016: different files.

## Implementation Strategy

1. **MVP**: Phases 1–3 → the user can take a targeted final exam on the phone. Stop and check with the user if time is short (exam at the end of December 2026).
2. **+US2**: result by source, so the recovery of old errors is visible.
3. **+US3**: highlight in the last week (the final days are near: ship with US2 if possible).
4. Polish, full suite, manual check, commit, then ask for merge and push.

## Phase 8: Convergence

- [X] T022 Update the design documents to the behavior now in the code: `specs/028-final-week-exam/research.md` R6 (final exam in the plan for 0–7 days, last 2 included; no topic items) plus a new R9 for the Domini card (thresholds 80% seen / 75% right from `saa_q`), `contracts/ui.md` §5 (plan item for `0 ≤ left ≤ 7`) and a new §7 (`#rdDom`, `data-act="dom:N"`, tap → practice on the domain), the "punto da confermare" note in `plan.md` Constitution Check, a scenario 8 in `quickstart.md`, and a computed "Dominio" entry in `data-model.md` per FR-010, FR-015, FR-016 (partial)
- [X] T023 In `public/app.js` change the pre-exam checklist item `w2.weak` ("Ripassa gli argomenti sotto il 70% (lezione + pratica mirata)") to point to the Domini card (e.g. "Porta ogni dominio alla spunta nella scheda Domini"), keeping the key `w2.weak` so saved ticks in `saa_check` stay valid, per FR-015 and US4 (partial)
- [X] T024 Align the edge case "Lista di ripasso più grande della quota" in `specs/028-final-week-exam/spec.md` with FR-005 and `composeFinal()` in `public/final.js` (order by lowest share of right answers only: the app stores no time of entry into the review list, and FR-014 forbids a new key), per spec Edge Cases / FR-005 (partial)
