---
description: "Task list for spec 025 — Integrazione dei contenuti open (MIT) del repository SAA-C03"
---

# Tasks: Integrazione dei contenuti open (MIT) del repository SAA-C03

**Input**: Design documents from `specs/025-mit-repo-import/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/ui.md, quickstart.md

**Tests**: richiesti (CLAUDE.md + quickstart.md): nuovi `tests/labs_unit.mjs`, `tests/plan_test.py`, `tests/labs_test.py`; aggiornati `progress_test.py`, `glossary_test.py`, `lesson_test.py`, `pwa_test.py`.

**Organization**: fasi per user story in ordine di priorità: US5 metodo di studio e US1 domande (P1), poi US6 laboratori, US2 flashcard, US3 schemi (P2), US4 pattern (P3).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: parallelizzabile (file diversi, nessuna dipendenza da task incompiuti)
- **[Story]**: US1 domande · US2 flashcard · US3 schemi · US4 pattern · US5 metodo di studio · US6 laboratori

## Regole comuni (task di contenuto)

- Fonte: repository `ChathurangaVKD/AWS-Certified-Solutions-Architect-Associate-SAA-C03`, commit `85e7e15`, MIT. Testi scaricati solo nello scratchpad; nel repository solo contenuti **riscritti e verificati**.
- Ogni fatto verificato sulla documentazione AWS ufficiale; regola dei 3 mesi; servizi ritirati o chiusi ai nuovi clienti mai come risposta/consiglio (research R3); provenienza con data-model.md "Provenienza" `origin`.
- Dopo ogni task di contenuto: `python3 tools/validate.py` → OK senza WARN; `lesson_stamp.py` sulle mini-lezioni nuove.

---

## Phase 1: Setup

- [X] T001 Create `CREDITS.md` at the repository root with the full MIT license text of the source repository, its link, commit `85e7e15`, the list of derived content types (questions, flashcards, diagrams, patterns, labs, study method) and the excluded parts (research R1, R2)
- [X] T002 [P] Create `public/credits.txt` with the same notice (the site publishes only `public/`) and add a "Crediti e licenze" link to the note at the bottom of the home in `public/index.html`
- [X] T003 [P] Create `specs/025-mit-repo-import/report.md` skeleton (tables: examined / imported / discarded with reason, per type; new concepts covered) per spec FR-012

---

## Phase 2: Foundational (Blocking Prerequisites)

- [X] T004 Accept the optional provenance field of data-model.md "Provenienza" `origin` (only `"mit-saa-c03"`) for questions in `tools/validate.py` (`OPTIONAL`) and for cards in the cards check of the same file; ERROR on any other value
- [X] T005 Show the provenance line "Adattata da: repository open SAA-C03 (MIT)" with a link to `credits.txt` under the sources for questions with `origin` (`public/app.js` `expHTML` and `review()`) and on the back of cards with `origin` (`fcRender` in `public/app.js`), per contracts/ui.md
- [X] T006 Add `labs.js` to `SHELL` in `public/sw.js`, bump `VERSION` to `saa-v5` (comment "v5: labs.js, spec 025"), and update the cache checks in `tests/pwa_test.py`

**Checkpoint**: validate OK; app invariata salvo il link ai crediti.

---

## Phase 3: User Story 5 - Metodo di studio adattato ai giorni rimasti (Priority: P1) 🎯 MVP

**Goal**: percorso, piano a fasce, checklist, obiettivo 85% nel pannello "Pronto all'esame?".

**Independent Test**: con date a 60, 14, 5, 1 e 0 giorni il pannello mostra percorso, piano e checklist attesi; le spunte restano dopo ricarica ed export/import.

- [X] T007 [US5] Add `saa_check` to `PDEF` (default `{}`) and validate it in `parseProg()` in `public/app.js` per data-model.md "Checklist pre-esame" (`saa_check` keys `w2|w1|d1|d0.<voce>`, boolean values; file without it valid; `format` stays 1)
- [X] T008 [US5] In `ready()` in `public/app.js` compute the path from days left per data-model.md "Percorso di studio" and show the line "Percorso: …" under the countdown (contracts/ui.md)
- [X] T009 [US5] Replace the 3-item plan in `ready()` with Mattina / Pomeriggio / Sera groups per research R7: action buttons with `data-act` (`lesson:<topic>`, `prac:<topic>`, `lab:<id>`, `wrong`, `fc`, `gl`, `exam`, `sprint`), weakest topic from `saa_topic`, review list from `saa_q`, exam/sprint cadence by path, no new topics when 2 days or fewer are left (spec FR-014, data-model.md "Percorso di studio"); keep the existing done/todo marks
- [X] T010 [US5] Add the delegated handler for `data-act` in `public/app.js` (opens atlas card of a topic, starts practice on a topic, opens a lab when US6 exists — otherwise the button is not rendered —, review, flashcards, glossary, exam, sprint)
- [X] T011 [US5] Add the pre-exam checklist for the current period (14–8 days `w2`, 7–2 `w1`, 1 `d1`, 0 `d0`) to `ready()` in `public/app.js` with items adapted from the roadmap to the app and to the online exam (rewritten in Italian), checkbox buttons ≥ 44 px saving to `saa_check`
- [X] T012 [US5] Add the readiness target "85% nelle ultime 3 simulazioni" (mean of c/n of the last 3 `saa_hist` entries with mode Esame or Sprint) to the checks of `ready()` in `public/app.js`; adapt `#rdChecks`/`#rdPlan` styles in `public/styles.css` (group titles, checklist)
- [X] T013 [P] [US5] Create `tests/plan_test.py` (360 px, light and dark) with the checks of quickstart.md for `plan_test.py`, and add `saa_check` cases to `tests/progress_test.py` (exported/imported, file without it accepted, invalid value rejected)
- [X] T014 [US5] Update `tests/ready_test.py` if its expectations on the old 3-item plan change, keeping its other checks

**Checkpoint**: MVP del metodo di studio utilizzabile da subito.

---

## Phase 4: User Story 1 - Domande nuove sui concetti scoperti (Priority: P1)

**Goal**: ~30 domande originali su circa 20 concetti di research R3.

**Independent Test**: ogni concetto scelto ha ≥ 1 domanda `q-09xx` con `origin`, mini-lezione e fonti; nessun duplicato.

- [X] T015 [US1] Confirm each concept of research R3 against the SAA-C03 in-scope services list (exam guide) and the retired list in `tools/validate.py`; record kept/discarded concepts with reasons in `specs/025-mit-repo-import/report.md`
- [X] T016 [US1] Write the questions for areas Governance, Compute ibrido and Front-end e mobile in `public/bank.json` (ids from the reserved block of data-model.md "Question — domande nuove", `origin` per data-model.md "Provenienza", `kind`/`qual` per spec 024, `originality.py` → OK) with mini-lessons in `public/learn.json`; validate and stamp
- [X] T017 [US1] Write the questions for areas Monitoraggio and Systems Manager in `public/bank.json` (with `kind`/`qual`) + mini-lessons in `public/learn.json`; validate, stamp, originality
- [X] T018 [US1] Write the questions for areas Migrazione ("7 Rs"), Dati and Edge e ibrido in `public/bank.json` (with `kind`/`qual`) + mini-lessons in `public/learn.json`; validate, stamp, originality
- [X] T019 [US1] Check domain weights stay within ±2 of 30/26/24/20 and that no new question duplicates an existing one (same concept, same correct service, similar scenario); add glossary cards in `public/learn.json` for the new services cited by the answers when missing (same schema as spec 023); update the report counts
- [X] T020 [US1] Run `python3 tools/check_refs.py` → OK

(T016–T018 modificano gli stessi file: in sequenza.)

---

## Phase 5: User Story 6 - Laboratori interattivi (Priority: P2)

**Goal**: 9 laboratori corretti e verificati, nell'atlante e nel piano.

**Independent Test**: tutti i casi di `tests/lab_cases.json` passano in Node; ogni laboratorio si apre e calcola a 360 px.

- [X] T021 [P] [US6] Create `tests/lab_cases.json` with ≥ 3 cases per lab (input, expected result, AWS doc URL) per research R8 and data-model.md "Lab", including edge cases (explicit deny vs SCP, missing ephemeral ports, /28 subnet, M-of-N with missing data)
- [X] T022 [US6] Create `public/labs.js` exporting the 9 labs with the fields of data-model.md "Lab" (`Lab.id`, `Lab.topic`, `Lab.title`, `Lab.rule`, `Lab.refs`, `Lab.run`, `Lab.origin`) as pure functions plus a `labHTML(id)` renderer (inputs ≥ 44 px, result with numbered steps, rule, sources, provenance, "Pratica su questo argomento"); prices as editable parameters with Region and date
- [X] T023 [P] [US6] Create `tests/labs_unit.mjs` that imports `public/labs.js` in Node and runs every case of `tests/lab_cases.json`
- [X] T024 [US6] In `public/app.js` add the "Laboratori" jump entry and section `#t-labs` in `atlas()`, "Laboratorio: …" buttons in the linked topic cards, opening in the links sheet; never reachable during an exam/sprint in progress; enable `lab:<id>` actions in the plan of US5
- [X] T025 [P] [US6] Create `tests/labs_test.py` (360 px, light and dark) with the checks of quickstart.md for `labs_test.py`

---

## Phase 6: User Story 2 - Flashcard nuove (Priority: P2)

**Goal**: ~30 carte nuove (concetti di US1 e mnemoniche verificate).

**Independent Test**: nessun fronte duplicato; ogni carta con fonte e provenienza.

- [X] ~~T026~~ [US2] **Annullato (12/12/2026)**: l'utente non usa le flashcard; la funzione è stata tolta dall'app (cards.json, modalità Flashcard, saa_cards, flashcard_test.py; service worker saa-v7). Originale: Write the new cards in `public/cards.json` per data-model.md "Card — carte nuove" (ids from the next free `c-NNN`, `origin`; mnemonic cards with the "How to remember:" front) per research R4; validate; update the report

---

## Phase 7: User Story 3 - Schemi per gli argomenti senza schema (Priority: P2)

**Goal**: 22/22 argomenti con schema.

**Independent Test**: i 6 schemi nuovi a 360 px in entrambi i temi; lezioni con "Come leggere lo schema".

- [X] T027 [US3] Draw the 6 SVG diagrams of research R5 (`ebs`, `files`, `mon`, `iac`, `cont`, `cost`) in `DG` of `public/diagrams.js` with the existing helpers and classes, English labels, a caption with the provenance
- [X] T028 [US3] Add `how` to the 6 topic lessons in `public/learn.json` (required by `tools/learn_check.py` once the diagrams exist); validate
- [X] T029 [P] [US3] Extend `tests/lesson_test.py` (or `tests/smoke_test.py`) to assert that all 22 atlas cards contain a diagram and that the page has no horizontal scroll at 360 px

---

## Phase 8: User Story 4 - Pattern d'esame (Priority: P3)

**Goal**: ≥ 40 pattern nella sotto-scheda "Pattern" del glossario.

**Independent Test**: ogni pattern ha i campi richiesti e almeno un collegamento; export con la sezione dei pattern.

- [X] T030 [US4] Add the `patterns` section checks to `tools/learn_check.py` per data-model.md "Pattern" (`Pattern.group`, `Pattern.req`, `Pattern.svc`, `Pattern.arch`, `Pattern.trap`, `Pattern.cmp`, `Pattern.refs`, `Pattern.origin`; id `p-NNN`), print the count and next id
- [X] T031 [US4] Write ≥ 40 patterns in `public/learn.json` per research R6 (one per distinct requirement, verified, linked to glossary keys and comparisons)
- [X] T032 [US4] Render the "Pattern" sub-tab, search/filter support and the "## Pattern d'esame" export section in `public/learn.js` and `public/app.js` (`#glTabs`, `renderGl`, `exportMd`) per contracts/ui.md
- [X] T033 [P] [US4] Extend `tests/glossary_test.py` with the Pattern sub-tab and the export section

---

## Phase 9: Polish & Cross-Cutting Concerns

- [ ] T034 [P] Update `docs/SPEC.md`, `CLAUDE.md` (structure: labs.js, credits, new tests; rule on third-party MIT content and `origin`; reserved id block) and `docs/QUESTION-GUIDE.md` (adapting MIT content, provenance)
- [ ] T035 [P] Write `docs/specs/025-mit-repo-import.md` in the format of the previous specs
- [ ] T036 Complete `specs/025-mit-repo-import/report.md` (100% of examined items accounted for, SC-005)
- [ ] T037 Run all checks of quickstart.md (validate, lesson_stamp, compare_bank, check_refs, labs_unit) and all Playwright tests (plan, labs, the updated ones and all existing) → OK
- [ ] T038 Manual check of quickstart.md "Prova a mano" on the phone
- [ ] T039 Commit on `feature/mit-repo-import` (never the PDFs or third-party downloads) and ask the user "merge su main e push?"

---

## Dependencies & Execution Order

- Setup (T001–T003) → Foundational (T004–T006) → stories.
- **US5** (T007–T014): dopo la Phase 2; T010 abilita `lab:` solo dopo T024.
- **US1** (T015–T020): dopo la Phase 2; indipendente da US5.
- **US6** (T021–T025): dopo T006 (`labs.js` in cache); T024 tocca `app.js` dopo US5.
- **US2** (T026): dopo US1 (carte sui concetti nuovi).
- **US3** (T027–T029): indipendente; T028 dopo T027.
- **US4** (T030–T033): T031 dopo US1 (schede del glossario dei servizi nuovi).
- Polish alla fine. File condivisi (`app.js`, `learn.json`, `bank.json`): task in sequenza.

### Parallel Opportunities

- T002 e T003 con T001; T013 con T007–T012; T021 e T023 con T022; T025 dopo T024 ma in parallelo con US2; T029, T033, T034, T035 in parallelo.

## Parallel Example: User Story 6

```text
Task: "T021 [P] [US6] Create tests/lab_cases.json"
Task: "T023 [P] [US6] Create tests/labs_unit.mjs"
```

## Implementation Strategy

1. **MVP**: Phase 1–3 (crediti + metodo di studio) → test → merge possibile (con il sì dell'utente): l'utente lo usa subito ogni giorno fino all'esame.
2. US1 domande nuove, poi US6 laboratori.
3. US2 flashcard e US3 schemi.
4. US4 pattern, report, documenti.
