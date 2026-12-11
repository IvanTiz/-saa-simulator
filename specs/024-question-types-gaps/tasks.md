---
description: "Task list for spec 024 — Tipi di domanda e domande sulle lacune"
---

# Tasks: Tipi di domanda e domande sulle lacune

**Input**: Design documents from `specs/024-question-types-gaps/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/ (ui.md, tools.md), quickstart.md

**Tests**: richiesti (CLAUDE.md + quickstart.md): nuovo `tests/types_test.py`, controlli in `tools/validate.py`, `tools/originality.py` locale.

**Organization**: fasi per user story in ordine di priorità: US1 e US2 (P1), US3 e US4 (P2), US5 (P3).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: parallelizzabile (file diversi, nessuna dipendenza da task incompiuti)
- **[Story]**: US1 pratica per tipo · US2 domande sulle lacune · US3 Choose three · US4 report · US5 calibrazione

## Regole comuni (tutti i task di contenuto)

- **Copyright**: il testo dei set TD e della Official Study Guide non entra mai nel repository né nell'output dei comandi; si lavora su estrazioni nello scratchpad; nel repository solo numeri aggregati e nomi di concetti (spec FR-001).
- Domande nuove: stile d'esame, inglese, fonti AWS verificate, regola dei 3 mesi, servizi dismessi mai come risposta, regole R1–R4, prossimo id libero, mini-lezione (spec 023), `kind` e `qual` (data-model.md `Question.kind`, `Question.qual`); fatti mai presi dalla Study Guide 2017 (research R3b).
- Dopo ogni task di contenuto: `validate.py` → OK senza WARN; `lesson_stamp.py` sulle mini-lezioni nuove; `originality.py` sulle domande nuove.

---

## Phase 1: Setup

- [X] T001 Verify that `.gitignore` excludes `exam prep 11/`, `exam prep 11.zip` and `AWS Certified Solutions Architect Official Study Guide*.pdf`, and that `git status` shows none of them
- [X] T002 [P] Create `tools/pdftext.py` helper (used by T013 and T014): given a folder or PDF paths, run `pdftotext -layout` into a temporary directory outside the repository (`tempfile.mkdtemp`) and return the text per file; exit with a message (code 0) when the inputs or `pdftotext` are missing

---

## Phase 2: Foundational (Blocking Prerequisites)

**⚠️ CRITICAL**: classificazione e regole della banca servono a tutte le storie.

- [X] T003 Add the fields of data-model.md `Question.kind` and `Question.qual` to `REQUIRED` in `tools/validate.py` with enum checks, plus the WARN rules of data-model.md "Regole di validazione" for `qual` vs text, uppercase MOST/LEAST with `qual` = none, and `kind` = config without a configuration element; print distributions by kind, qual, format and domain; update the module docstring
- [X] T004 Update the multi-answer rule in `tools/validate.py` per data-model.md `Question.answers` and `Question.options` (2 answers ⇒ "(Choose two.)" and 5 options; 3 answers ⇒ "(Choose three.)" and 6 options); keep R1–R4 working for 3 answers
- [X] T005 Create `tools/classify.py` per contracts/tools.md: without arguments print the distribution; with `--propose` fill missing `kind`/`qual` (data-model.md `Question.kind`, `Question.qual`) using the rules of research R5, never touching `updated`, ids, answers or text, and list the uncertain questions
- [X] T006 Run `python3 tools/classify.py --propose` on `public/bank.json`, then review the proposals by hand topic by topic (22 topics), fixing every uncertain case and every WARN of T003 (done when every question listed by `classify.py --uncertain` has been decided by hand and `validate.py` reports 0 WARN); record the final distribution in `specs/024-question-types-gaps/report.md` (section "Banca prima del blocco")
- [X] T007 Confirm `python3 tools/compare_bank.py main` → OK (only `kind`/`qual` added) and `python3 tools/validate.py` → OK, zero WARN

**Checkpoint**: tutte le 626 domande hanno tipo e qualificatore validi.

---

## Phase 3: User Story 1 - Esercitarsi per tipo di domanda (Priority: P1) 🎯 MVP

**Goal**: filtro per tipo, tag dopo la verifica, sezione home per tipo.

**Independent Test**: pratica filtrata su un tipo → tutte le domande di quel tipo; tag visibili dopo "Verifica" e non durante lo Sprint; home con barre per tipo e "Pratica su questo tipo".

- [X] T008 [US1] Add the select `#pKind` ("Tutti i tipi" + the 6 Italian labels of data-model.md `Question.kind`) to the Pratica mirata card in `public/index.html`, and a `#kinds` container after `#weak` in the home
- [X] T009 [US1] In `public/app.js`: constants for the labels of data-model.md `Question.kind` and `Question.qual`; `startPrac` filters by `#pKind` together with domain and topic; `startPrac` from a "Pratica su questo tipo" button (`data-kind`) sets the filter and starts
- [X] T010 [US1] In `public/app.js` `render()` and `review()`: show a tag "Tipo · qualificatore" (qualificatore omitted when `none`) only when the answer is revealed (practice/ripasso after Verifica, review after submission), never during an exam or sprint in progress (contracts/ui.md)
- [X] T011 [US1] In `public/app.js` `home()`: section "Tipi di domanda" in `#kinds` computed from `saa_q` and `kind` per research R8 (≥ 5 answers per type, red bar below 70%, "Pratica su questo tipo" button ≥ 44 px), hidden when no type has 5 answers; no new localStorage keys
- [X] T012 [P] [US1] Create `tests/types_test.py` (360 px, light and dark) with the US1 checks of quickstart.md (filter, tags shown/hidden, home section and its button, progress export unchanged, 44 px, no horizontal scroll)

**Checkpoint**: MVP utilizzabile con la banca classificata.

---

## Phase 4: User Story 3 - Domande "Choose three" (Priority: P2)

**Goal**: formato a tre risposte nella banca e nell'app.

**Independent Test**: una "Choose three" funziona in pratica, esame, revisione e mini-lezione.

- [X] T022 [US3] Generalize the multi-answer UI in `public/app.js` and `public/index.html`: tag "Choose two"/"Choose three" from `answers.length` (data-model.md `Question.answers`), "Scegli N risposte", "Selezionate n/N", review tags; partial answers already count as wrong (verify)
- [X] T023 [US3] Check `public/learn.js` mini-lesson title and distractor rows for 3 correct answers ("Perché A, C e E", 3 rows) and fix if needed
- [X] T024 [US3] Write ≥ 5 original "Choose three" questions on high-priority gaps (6 options, data-model.md `Question.options`) in `public/bank.json` with mini-lessons in `public/learn.json`, after T013 (originality tool) of Phase 5; counted in T020
- [X] T025 [P] [US3] Add to `tests/types_test.py` the "Choose three" checks of quickstart.md (selection counter, Verifica enabled only at 3, 3 distractor rows, partially right = wrong in exam)

---

## Phase 5: User Story 2 - Domande originali sulle lacune (Priority: P1)

**Goal**: ~80 domande originali sulle lacune ad alta priorità (research R2, R9), con mini-lezione.

**Independent Test**: ogni lacuna alta del report ha almeno una domanda nuova; tutte passano validate, check_refs, lesson_stamp e originality.

- [X] T013 [P] [US2] Create `tools/originality.py` per contracts/tools.md and research R7 (8-word shared sequences, trigram Jaccard ≥ 0.25 fails; compares against the TD sets and the Study Guide via `tools/pdftext.py`; prints only ids and scores; code 0 with "set non disponibili" when the folder is missing)
- [X] T014 [P] [US2] Create `tools/td_report.py` per contracts/tools.md (formats, domains, kinds, qualifiers, lengths, service gap table of research R2; output only numbers and service/concept names)
- [X] T015 [US2] Write the gap table in `specs/024-question-types-gaps/report.md` with the fields of data-model.md `Gap.nome`, `Gap.area`, `Gap.priorità`, `Gap.fonte`, `Gap.stato`, `Gap.domande`, starting from research R2 and the output of T014 (high priority = the 9 areas of research R2)
- [X] T016 [US2] Write the new questions for area "Migrazione e ibrido" (≥ 25 `migration`, ≥ 8 multi-response, ≥ 5 `config`, research R9) in `public/bank.json` with mini-lessons in `public/learn.json`; run validate, `lesson_stamp.py`, `originality.py`
- [X] T017 [US2] Write the new questions for areas "Compute e scaling" and "Container" (≥ 8 multi-response, ≥ 5 `config`, ≥ 5 `qualifier`) in `public/bank.json` + mini-lessons in `public/learn.json`; same checks
- [X] T018 [US2] Write the new questions for areas "Monitoraggio", "Database" and "Storage file" (≥ 7 multi-response, ≥ 5 `config`, ≥ 5 `qualifier`) in `public/bank.json` + mini-lessons in `public/learn.json`; same checks
- [X] T019 [US2] Write the new questions for areas "Sicurezza di rete", "Analytics" and "Altro" (≥ 7 multi-response, ≥ 5 `config`, ≥ 5 `qualifier`) in `public/bank.json` + mini-lessons in `public/learn.json`; same checks
- [X] T020 [US2] Check the block totals against research R1/R9 and spec SC-005 for **all 6 kinds** (≥ 30 multi-response overall including US3, ≥ 20 `config`, ≥ 25 `migration`, ≥ 15 `qualifier`, no kind below half of its TD share, domains within ±2 of 30/26/24/20) and update the gap table states and ids in `specs/024-question-types-gaps/report.md`
- [X] T021 [US2] Run `python3 tools/check_refs.py` → OK on the new `refs`

(T016–T019 modificano gli stessi file: in sequenza.)

---

## Phase 6: User Story 4 - Report di confronto (Priority: P2)

**Goal**: report completo banca vs TD vs Study Guide (vs esempi SAA-C03 se disponibili).

**Independent Test**: il report ha le tabelle delle fonti, le lacune con stato e nessun testo copiato.

- [X] T026 [US4] Extend `tools/td_report.py` to also read the Official Study Guide (formats and kinds only) and, if present in `exam prep 11/`, the SAA-C03 sample-questions PDF
- [X] T027 [US4] Complete `specs/024-question-types-gaps/report.md`: tables per source (domains, kinds, qualifiers, formats, words), calibration targets of research R1 with "prima" and "dopo il blocco" values, note on the Study Guide edition (2017, SAA-C00) and on facts that differ from current AWS docs

---

## Phase 7: User Story 5 - Calibrare la banca (Priority: P3)

**Goal**: ritocchi di stile sulle domande esistenti dove il report mostra differenze.

**Independent Test**: `compare_bank.py main` → OK, mini-lezioni toccate rilette e marcate.

- [X] T028 [US5] Revise up to 30 existing questions flagged by the report (shortest scenarios of under-represented kinds, missing qualifier wording) in `public/bank.json` without changing id, answers, domain or topic; set `updated`; re-read and stamp their mini-lessons in `public/learn.json` with `tools/lesson_stamp.py`
- [X] T029 [US5] Run `python3 tools/compare_bank.py main` → OK and `python3 tools/originality.py` on the revised ids

---

## Phase 8: Polish & Cross-Cutting Concerns

- [X] T030 [P] Update `docs/QUESTION-GUIDE.md` (kinds, qualifiers, Choose three, originality rule, third-party material)
- [X] T031 [P] Update `docs/SPEC.md` (data model `kind`/`qual`, formats, features, backlog, acceptance) and `CLAUDE.md` (structure, commands, rule on third-party material, Choose three)
- [X] T032 [P] Write `docs/specs/024-question-types-gaps.md` in the format of the previous specs
- [X] T033 Run quickstart.md checks: validate, compare_bank, check_refs, lesson_stamp, classify, originality, td_report
- [X] T034 Run all Playwright tests (types + the 12 existing) with the server on port 8791 → OK
- [ ] T035 Manual check of quickstart.md "Prova a mano" on the phone
- [X] T036 Commit on `feature/question-types` (never the PDFs) and ask the user "merge su main e push?"

---

## Dependencies & Execution Order

- Setup → Foundational (T003–T007) → stories.
- **US1** (T008–T012): dopo la Phase 2. MVP.
- **US3** (Phase 4: T022–T025): dopo US1; T024 dopo T013 (originalità, Phase 5); T025 dopo T012.
- **US2** (Phase 5: T013–T021): dopo la Phase 2; T016–T019 dopo T013 e T015. Le domande nuove devono avere `kind`/`qual` (Phase 2).
- **US4**: T026 dopo T014; T027 dopo T020.
- **US5**: dopo US4 (il report indica le domande da rivedere).
- Polish alla fine.

### Parallel Opportunities

- T002 con T001; T012 con T008–T011; T013 e T014 insieme; T025 con T022–T024; T030–T032 insieme.

## Parallel Example: User Story 2

```text
Task: "T013 [P] [US2] Create tools/originality.py"
Task: "T014 [P] [US2] Create tools/td_report.py"
```

## Implementation Strategy

1. **MVP**: Phase 1–3 (classificazione + pratica per tipo) → test → si può già fare il merge (con il sì dell'utente).
2. US3 (Choose three nell'app) subito dopo, perché le domande nuove di US2 ne includono alcune.
3. US2 a gruppi di aree (T016–T019), ognuno chiuso da validate, originality e lesson_stamp.
4. US4 report, poi US5 calibrazione se resta tempo prima dell'esame.
