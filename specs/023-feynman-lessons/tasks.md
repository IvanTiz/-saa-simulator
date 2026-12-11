---
description: "Task list for spec 023 — Lezioni Feynman, glossario e collegamenti dopo ogni risposta"
---

# Tasks: Lezioni Feynman, glossario e collegamenti dopo ogni risposta

**Input**: Design documents from `specs/023-feynman-lessons/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/ (learn-json.md, ui.md, export-md.md), quickstart.md

**Tests**: richiesti (CLAUDE.md "Prima di consegnare" + quickstart.md): nuovi `tests/lesson_test.py` e `tests/glossary_test.py`, aggiornamento di `tests/pwa_test.py`, controlli in `tools/validate.py`.

**Organization**: tasks grouped by user story. Ordine delle fasi = priorità della spec: US1, US2, US5 (P1), poi US3, US4 (P2).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: parallelizzabile (file diversi, nessuna dipendenza da task incompiuti)
- **[Story]**: US1 mini-lezione · US2 lezione per argomento · US3 revisione/ripasso errori · US4 confronti · US5 glossario e FAQ
- Percorsi relativi alla radice del repository. Comandi Playwright su Windows: `.venv/Scripts/python`.

## Regole comuni per tutti i task di contenuto

- Fatti solo dalla documentazione ufficiale AWS (docs.aws.amazon.com, aws.amazon.com); regola dei 3 mesi; servizi dismessi mai come risposta (elenco `RETIRED` in `tools/validate.py`).
- Lingua ibrida (spec, "Lingua"; data-model colonne "Lingua"): spiegazioni in italiano, keyword/regole/sintesi/schede in inglese.
- `exam prep 11/exam prep 11/SAA-C03_Prompt-.md` = modello di struttura; `AWS-EXAMPREP.txt` = solo stile (research R10): nessun fatto copiato senza verifica. Nessun testo della dispensa del corso.
- Markup nei testi: solo `**…**` e `` `…` `` (data-model.md "Markup nei testi").
- Dopo ogni task di contenuto: `python3 tools/validate.py` → OK senza WARN.

---

## Phase 1: Setup

**Purpose**: file dati e registrazione offline

- [X] T001 Create `public/learn.json` with `{"format": 1, "topics": {}, "compare": {}, "questions": {}, "glossary": {}, "faq": {}}` per contracts/learn-json.md
- [X] T002 [P] Add `learn.json` to `SHELL` and bump `VERSION` to `saa-v4` (comment: "v4: learn.json, spec 023") in `public/sw.js`
- [X] T003 [P] Assert `learn.json` is in the offline cache and the cache name is `saa-v4` in `tests/pwa_test.py`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: validazione, caricamento, markup e pannello condivisi da tutte le storie

**⚠️ CRITICAL**: nessuna storia può iniziare prima della fine di questa fase

- [X] T004 Load `public/learn.json` in `tools/validate.py` (absent file → print "learn.json: assente", no error); check top-level keys and `format == 1`; reject unknown fields per section; update the module docstring with the learn.json format summary
- [X] T005 Implement Comparison checks in `tools/validate.py`: id pattern `k-NNN` unique, print next free `k-NNN`, and the rules of data-model.md `Comparison.t`, `Comparison.rows`, `Comparison.rule`, `Comparison.topics`, `Comparison.refs` (refs via existing `valid_ref`); WARN when a `RETIRED` service is the first cell of a row or appears in `Comparison.rule` without the words "retired"/"closed" (data-model.md "Regole di validazione")
- [X] T006 [P] Create `tools/lesson_stamp.py`: compute the fingerprint of data-model.md `MiniLesson.h`; with ids as arguments rewrite `h` (and `updated` to today) for those entries in `public/learn.json` preserving key order and 1-space indentation like `bank.json`; without arguments list mini-lessons whose `h` is stale; exit 1 on unknown ids
- [X] T007 [P] Extend `tools/check_refs.py` to also check `refs` of `compare`, `topics` and `glossary` in `public/learn.json` (file optional)
- [X] T008 Add global `LN` (empty sections by default) and a non-blocking `fetch("learn.json")` in `public/app.js` per research R5: not part of the `Promise.all` that enables the home; on success validate shape (`format===1`, objects) and keep only well-typed entries, then re-render atlas and glossary entry points; on error keep `LN` empty with no console error
- [X] T009 Add helper `md(s)` in `public/app.js`: `esc()` first, then convert only `**x**` → `<b>` and `` `x` `` → `<code>` (data-model.md "Markup nei testi")
- [X] T010 Add the overlay container `#sheet` (title, close button, body) to `public/index.html` and its styles in a new "lezione" section of `public/styles.css` (full-screen, scrollable body, close button ≥ 44 px, only existing CSS variables so the `@supports not` fallback still applies)
- [X] T011 Implement `openSheet(title, html, opener)` / `closeSheet()` in `public/app.js` per contracts/ui.md §2 and §5: `role="dialog"`, `aria-modal`, focus on Chiudi, Esc closes, focus returns to opener; the global keydown handler ignores A–E/arrows while the sheet is open; scroll position of the page preserved
- [X] T012 [P] Add `.tblw` (table wrapper with internal horizontal scroll) and monospace `pre.tree` styles in `public/styles.css` so tables and trees never widen the page at 360 px

**Checkpoint**: `validate.py` OK on the empty `learn.json`; app identical to before; all existing tests pass.

---

## Phase 2b: Contenuto base — confronti (blocking per il contenuto di US1, US2, US5)

**Purpose**: i confronti fanno parte del blocco 1 (FR-022) e vengono collegati da mini-lezioni, lezioni e schede: si scrivono prima, così ogni contenuto successivo li collega alla prima stesura.

- [X] T050 Write the comparisons in `public/learn.json` (fields per data-model.md Comparison; `k-001` = logging and monitoring from contracts/learn-json.md, then the groups listed in research R9)

---

## Phase 3: User Story 1 - Mini-lezione dopo ogni risposta in pratica (Priority: P1) 🎯 MVP

**Goal**: dopo "Verifica" in Pratica la spiegazione diventa una mini-lezione in 7 sezioni con collegamenti.

**Independent Test**: Pratica su un argomento con mini-lezioni → dopo "Verifica" 7 sezioni nell'ordine di contracts/ui.md §1, una riga per opzione sbagliata con la lettera corretta dopo il mescolamento; senza mini-lezione → spiegazione attuale; i collegamenti si aprono e chiudono con un tocco senza cambiare lo stato.

### Validation for User Story 1

- [X] T013 [US1] Implement MiniLesson checks in `tools/validate.py` per data-model.md `MiniLesson.simple`, `MiniLesson.kw` (each `t` found case-insensitively in the question text), `MiniLesson.req` (WARN if an uppercase qualifier MOST/LEAST/BEST/FASTEST present in the question is not cited), `MiniLesson.why`, `MiniLesson.no` (keys exactly the wrong option indexes → ERROR otherwise), `MiniLesson.rule`, `MiniLesson.cmp`, `MiniLesson.cards`, `MiniLesson.gl`, `MiniLesson.h` (stale → ERROR "mini-lezione da rileggere: la domanda è cambiata"), `MiniLesson.updated`, plus the total-length limit in data-model.md "Limite complessivo"; WARN when a `RETIRED` service appears in `MiniLesson.rule` (data-model.md "Regole di validazione"); keys must be existing question ids
- [X] T014 [US1] Add in `tools/validate.py` the rule "question id ≥ q-0627 without mini-lesson → ERROR" (`LESSON_FROM = 627`, research R8) and print `lessons: N/M` with per-topic coverage

### Implementation for User Story 1

- [X] T015 [US1] Write `lessonHTML(it)` in `public/app.js` rendering the 7 sections of contracts/ui.md §1 with `h3`/`h4` headings and classes `.ln-simple`, `.ln-kw`, `.ln-req`, `.ln-why`, `.ln-no`, `.ln-rule`, `.ln-links`; distractor rows show the current letter `L[it.o.indexOf(k)]` + the first ~50 characters of `q.options[k]`, highlighting the option selected by the user (FR-017); "Perché B" title uses the current letter(s) of the correct answer(s)
- [X] T016 [US1] Change `expHTML(it)` in `public/app.js`: keep the outcome line; if `LN.questions[q.id]` exists render `lessonHTML` + `srcHTML(q)` instead of `q.explanation`, else keep today's output unchanged (FR-016)
- [X] T017 [US1] Implement link buttons in `.ln-links` and their handlers in `public/app.js`: "Argomento: <nome>" → `openSheet` with topic name, `diag(topic)`, key points and links (topic lesson added in US2); "Confronta: <t>" for each `cmp` → comparison table (title, `.tblw` table with fixed headers Service · What it does · Question it answers · Keywords, rule, sources); "Flashcard · N" → linked cards front+back without answer buttons and without touching `saa_cards` (FR-021); skip links whose target is missing
- [X] T018 [P] [US1] Style the mini-lesson in `public/styles.css` ("lezione" section): compact section spacing, keyword chips, highlighted rule box, link buttons ≥ 44 px, readable in light and dark themes; make the question controls bar (`#ctrl` with "Avanti") sticky at the bottom of the viewport in Pratica/Ripassa errori so it stays reachable while the mini-lesson is open (spec edge case "Testo lungo sul telefono")
- [X] T019 [P] [US1] Create `tests/lesson_test.py` (360 px, light and dark, pattern of `tests/flashcard_test.py`) covering the US1 bullets of quickstart.md §2: 7 sections in order, one distractor row per wrong option with correct letter after shuffle, a "Choose two" with 3 rows, fallback without mini-lesson, sheet open/close keeps `S.cur`/selection, `saa_cards` unchanged, "Avanti" visible in the viewport with the mini-lesson open, `learn.json` 404 via `page.route` → app works without page errors, `learn.json` delayed 3 s via `page.route` → home buttons enabled before it arrives (plan Performance Goals), targets ≥ 44 px, `scrollWidth ≤ 360`

### Content for User Story 1 (blocco 1, research R9)

- [X] T020 [US1] Choose the block-1 questions (≥ 5 per topic, ≥ 110 in total, priority per research R9, at least one "Choose two" per topic where present) and record the list in `specs/023-feynman-lessons/block1.md`
- [X] T021 [P] [US1] Write mini-lessons for the block-1 questions of topics msg, s3, sec in `specs/023-feynman-lessons/tmp/ml-1.json` (fields per data-model.md MiniLesson; `h` is stamped in T024b)
- [X] T022 [P] [US1] Write mini-lessons for the block-1 questions of topics iam, edge, db, data, ddb in `specs/023-feynman-lessons/tmp/ml-2.json`
- [X] T023 [P] [US1] Write mini-lessons for the block-1 questions of topics ec2, elb, files, conn, vpc, mon in `specs/023-feynman-lessons/tmp/ml-3.json`
- [X] T024 [P] [US1] Write mini-lessons for the block-1 questions of topics cost, dr, ebs, cont, sgnacl, wa, iac, infra in `specs/023-feynman-lessons/tmp/ml-4.json`
- [X] T024b [US1] Merge `specs/023-feynman-lessons/tmp/ml-*.json` into `questions` of `public/learn.json`, stamp `h` with `python3 tools/lesson_stamp.py <ids>`, run `validate.py`, delete `specs/023-feynman-lessons/tmp/`

(T021–T024 scrivono ciascuno in un proprio file temporaneo, con lo stesso formato `{"q-NNNN": MiniLesson}`: per questo sono `[P]`.)

**Checkpoint**: US1 completa — validate OK, `lesson_test.py` (parte US1) OK, prova a mano in Pratica.

---

## Phase 4: User Story 2 - Lezione Feynman per argomento nell'atlante (Priority: P1)

**Goal**: ogni scheda dell'atlante ha la sezione "Lezione" e la copertura delle mini-lezioni.

**Independent Test**: 22 schede con idea, analogia, regole, trappole, sintesi, fonti; nessuno scroll orizzontale; "Pratica"/"Flashcard" invariati.

- [X] T025 [US2] Implement TopicLesson checks in `tools/validate.py` per data-model.md `TopicLesson.idea`, `TopicLesson.analogy`, `TopicLesson.how` (required when `DG` in `public/diagrams.js` has the topic: read the keys with a regex), `TopicLesson.cmp`, `TopicLesson.nocmp`, `TopicLesson.rules`, `TopicLesson.traps`, `TopicLesson.sum`, `TopicLesson.refs`, `TopicLesson.gl`; keys must exist in `public/topics.json`; print `topic lessons: N/22`
- [X] T026 [US2] Write `topicLessonHTML(k)` in `public/app.js` per contracts/ui.md §3 ("L'idea", "Un paragone", "Come leggere lo schema", "Regole d'esame", "Trappole", "Da memorizzare" as `pre`, "Confronta: …" buttons) and insert it in `atlas()` after the course-guide line, plus the line "Mini-lezioni: N su M domande"; nothing rendered when the topic has no lesson
- [X] T027 [US2] Reuse `topicLessonHTML` in the "Argomento" sheet of T017 in `public/app.js`
- [X] T028 [P] [US2] Style `.ln-topic` in `public/styles.css`
- [X] T029 [P] [US2] Add to `tests/lesson_test.py` the atlas checks of quickstart.md §2 (section "Lezione" in all 22 cards, coverage line, buttons ≥ 44 px, no horizontal scroll)
- [X] T030 [US2] Write the 22 topic lessons in `public/learn.json` (fields per data-model.md TopicLesson; `cmp` links the comparisons written in T050)

**Checkpoint**: US1 e US2 funzionano insieme e separatamente.

---

## Phase 5: User Story 5 - Glossario e FAQ (Priority: P1)

**Goal**: vista Glossario sempre disponibile (tranne Esame/Sprint in corso) con schede a schema unico, Sintesi, FAQ, ricerca, export Markdown e stampa.

**Independent Test**: quickstart.md §2 `glossary_test.py` e prova a mano §3.5.

### Validation for User Story 5

- [X] T031 [US5] Implement GlossaryEntry checks in `tools/validate.py` per data-model.md `GlossaryEntry.name` (unique), `GlossaryEntry.short`, `GlossaryEntry.cat`, `GlossaryEntry.model`, `GlossaryEntry.scope` (enums), `GlossaryEntry.one`, `GlossaryEntry.has`, `GlossaryEntry.hasnt`, `GlossaryEntry.feat`, `GlossaryEntry.rel` (`to` existing key or `text:` prefix), `GlossaryEntry.tips`, `GlossaryEntry.map`, `GlossaryEntry.notes`, `GlossaryEntry.topics`, `GlossaryEntry.cmp`, `GlossaryEntry.refs`, `GlossaryEntry.st` (WARN when the `name` of an entry with `st: closed` appears in a `GlossaryEntry.tips` of any entry without the words "retired"/"closed"/"not for new"); key pattern `[a-z0-9-]+`
- [X] T032 [US5] Implement FaqItem checks in `tools/validate.py` per data-model.md `FaqItem.q`, `FaqItem.a`, `FaqItem.see`, `FaqItem.topics`; id `f-NNN` unique, print next free id and `faq: N`
- [X] T033 [US5] Add glossary coverage in `tools/validate.py` per research R15: for each entry (name, short, feature names, aliases) count questions whose correct option(s) mention it; print `glossary: N schede · copertura risposte X%` and the 10 most cited service names without an entry, taken from a hand-written candidate list `GLOSSARY_CANDIDATES` in the same file (official names + short forms, research R15)

### Implementation for User Story 5

- [X] T034 [US5] Add view `#gl` to `public/index.html` (header with search `type="search"`, Categoria and Argomento selects, counter, "Esporta Markdown", "Stampa / PDF"; sub-tabs Schede · Sintesi · FAQ; "← Torna alla domanda" button; list container), the third tab "Glossario" in `#tabs` (hidden until `LN.glossary` has entries) and a "Glossario" button in `#tbar`
- [X] T035 [US5] Extend `show()` and navigation in `public/app.js` per research R11 and contracts/ui.md §4: `gl` as a view; remember the previous view; "← Torna alla domanda" returns with `render()` and unchanged state; the `#tbar` button visible only when `S.mode !== "exam"` or after submission (never during an unsubmitted Exam/Sprint)
- [X] T036 [US5] Write `glCardHTML(key, hl)` in `public/app.js` with the section order of contracts/ui.md §4 (chips cat/model/scope, In una riga, Cosa ha, Cosa non ha ✕, Funzionalità chiave, Correlazioni grouped by type with buttons to existing entries, Trucchi per l'esame, mapping trees rendered as `pre.tree` with the indentation of contracts/export-md.md "Alberi", Note, Confronti, Fonti, badge for `st: closed`)
- [X] T037 [US5] Implement list rendering, search (name, short, feature names and aliases, `one`; feature match highlighted and card opened) and filters (category, topic) with counter in `public/app.js`; `Esc` clears the search
- [X] T038 [US5] Implement the "Sintesi" sub-tab in `public/app.js` per research R14 (one `pre` per category in data-model order, aligned arrows, features indented 2 spaces) and the "FAQ" sub-tab (`details` with question, `md(a)` and buttons to entries/comparisons)
- [X] T039 [US5] Implement `exportMd()` in `public/app.js` exactly per contracts/export-md.md (filtered or all entries, sections, escaping, only cited comparisons, file name `saa-glossario-AAAA-MM-GG.md`, Blob download, no `localStorage` data)
- [X] T040 [US5] Implement "Stampa / PDF" in `public/app.js` (open all `details`, `window.print()`, restore after `afterprint`) and the `@media print` rules in `public/styles.css` (only `#gl` content, no bars/buttons, `break-inside: avoid` per card)
- [X] T041 [US5] Make glossary entries linkable in `public/app.js` (FR-031): "Glossario: <name>" buttons in mini-lessons and topic lessons from `gl`, entry names in FAQ `see` and in comparisons' first column when an entry with that `name` exists; all open `glCardHTML` in the sheet; never rendered before an Exam/Sprint is submitted
- [X] T042 [P] [US5] Style the glossary in `public/styles.css` ("glossario" section): header, sub-tab buttons ≥ 44 px with `aria-pressed`, chips, ✕ list, trees, light/dark
- [X] T043 [P] [US5] Create `tests/glossary_test.py` (360 px, light and dark) covering every bullet of quickstart.md §2 for `glossary_test.py` (availability incl. hidden during Exam/Sprint, return to question, section order, relation navigation, search "flow logs", filters, Sintesi alignment, FAQ links, Markdown download content vs contracts/export-md.md, print emulation, offline, 44 px, no horizontal scroll)

### Content for User Story 5

- [X] T044 [US5] Run `python3 tools/validate.py` coverage (T033) with a provisional list and choose the ≥ 40 block-1 services (goal ≥ 80% answer coverage, SC-011); record the list in `specs/023-feynman-lessons/block1.md`
- [X] T045 [US5] Write the ≥ 40 glossary entries in `public/learn.json` (fields per data-model.md GlossaryEntry; start with `vpc` including the VPC Flow Logs mapping of contracts/learn-json.md), then write ≥ 20 FAQ items (data-model.md FaqItem; `f-001` = "Rilevare, indagare o bloccare"); add `gl` links to the block-1 mini-lessons and topic lessons

**Checkpoint**: le tre storie P1 sono complete e indipendenti.

---

## Phase 6: User Story 3 - Lezioni in revisione Esame/Sprint e Ripassa errori (Priority: P2)

**Goal**: stessa mini-lezione nella revisione dopo la consegna e in Ripassa errori; niente prima della consegna.

**Independent Test**: Sprint con una risposta sbagliata → nessuna lezione prima della consegna, mini-lezione in revisione; Ripassa errori → mini-lezione dopo "Verifica".

- [X] T046 [US3] Verify in `public/app.js` that `review()` and the "wrong" mode use `expHTML` (so they get the mini-lesson) and that nothing in `render()` shows `#exp`, lesson links or glossary links while `S.mode === "exam"` and not submitted; fix any path that bypasses `expHTML`
- [X] T047 [P] [US3] Add to `tests/lesson_test.py` the Exam/Sprint and Ripassa errori checks of quickstart.md §2 (no lesson before submission, mini-lesson in review, "Non sono sicuro" still works)

**Checkpoint**: `exam_test.py`, `timing_test.py`, `study_test.py` ancora OK.

---

## Phase 7: User Story 4 - Tabelle dei servizi confondibili (Priority: P2)

**Goal**: raccolta di confronti raggiungibile dall'atlante e da lezioni/mini-lezioni.

**Independent Test**: "Confronti" nella barra di salto elenca tutte le tabelle; ogni confronto collegato da una mini-lezione contiene il servizio giusto e quelli dei distrattori.

- [X] T048 [US4] Add the "Confronti" entry to `#jump` and the section `#t-cmp` listing all comparisons (each opens the sheet of T017) in `atlas()` in `public/app.js`; nothing shown when `LN.compare` is empty
- [X] T049 [P] [US4] Add to `tests/lesson_test.py` the "Confronti" list checks (all `k-NNN` listed, each opens, table inside `.tblw` without page scroll)
(Il contenuto dei confronti è T050 nella Phase 2b; i campi `cmp` di mini-lezioni, lezioni e schede si compilano quando vengono scritte.)

---

## Phase 8: Polish & Cross-Cutting Concerns

- [X] T051 [P] Update `docs/SPEC.md` (§3 functions: mini-lezione, lezione per argomento, confronti, glossario; §4 data model: `learn.json`; §6 backlog: spec 023; §7 acceptance: new tests)
- [X] T052 [P] Update `CLAUDE.md` (structure: `learn.json`, `lesson_stamp.py`, `lesson_test.py`, `glossary_test.py`; commands; language exception for lessons and glossary; rule "new questions from q-0627 need a mini-lesson"; ids `k-NNN`, `f-NNN`, glossary keys never reused)
- [X] T053 [P] Add the section "Mini-lezioni, lezioni, confronti e glossario" to `docs/QUESTION-GUIDE.md` (structure, language, lengths of research R7, style from the user's example, `lesson_stamp.py` workflow after editing a question)
- [X] T054 [P] Write `docs/specs/023-feynman-lessons.md` in the format of the previous specs (Stato, problema, contenuto, comportamento, dati, criteri di accettazione)
- [X] T055 Run `python3 tools/validate.py` (OK, zero WARN), `python3 tools/lesson_stamp.py` (nothing stale), `python3 tools/compare_bank.py main` (OK), `python3 tools/check_refs.py` (OK)
- [X] T056 Run all Playwright tests with the server on port 8791: `lesson_test.py`, `glossary_test.py`, `smoke_test.py`, `migration_test.py`, `pwa_test.py`, `progress_test.py`, `exam_test.py`, `sync_test.py`, `study_test.py`, `ready_test.py`, `flashcard_test.py`, `timing_test.py` → all OK
- [ ] T057 Manual check of quickstart.md §3 (full 65-question exam, topic review, glossary on phone, offline, export and print)
- [ ] T058 Commit on `feature/feynman-lessons` and ask the user "merge su main e push?" (memory: feature workflow; no merge/push without explicit yes)

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)** → **Foundational (Phase 2)** → stories.
- **US1 (Phase 3)**: dipende solo dalla Phase 2. È l'MVP.
- **US2 (Phase 4)**: dipende dalla Phase 2; T027 dipende da T017 (US1).
- **US5 (Phase 5)**: dipende dalla Phase 2 (sheet T011); T041 tocca il rendering di US1/US2 ma funziona anche senza.
- **US3 (Phase 6)**: dipende da US1 (`expHTML`).
- **Phase 2b (T050)**: dopo la Phase 2; precede il contenuto di US1 (T021–T024), US2 (T030) e US5 (T045).
- **US4 (Phase 7)**: solo interfaccia (T048–T049); dipende da T017 (tabella nel pannello).
- **Polish (Phase 8)**: dopo tutte le storie volute.

### Within Each Story

Validazione in `validate.py` → rendering in `app.js` → stile → test → contenuto. Il contenuto si scrive dopo la validazione, così ogni voce viene controllata subito.

### Parallel Opportunities

- T002, T003 in parallelo dopo T001.
- Phase 2: T006, T007, T012 in parallelo con T004–T005 e T008–T011 (file diversi).
- US1: T018 e T019 in parallelo con T015–T017; T021–T024 per gruppi di argomenti (con unione finale in `learn.json`).
- US5: T042 e T043 in parallelo con T036–T041.
- Polish: T051–T054 in parallelo.

## Parallel Example: User Story 1

```text
Task: "T018 [P] [US1] Style the mini-lesson in public/styles.css"
Task: "T019 [P] [US1] Create tests/lesson_test.py"
# poi, dopo T020:
Task: "T021 [P] [US1] mini-lessons msg, s3, sec"
Task: "T022 [P] [US1] mini-lessons iam, edge, db, data, ddb"
Task: "T023 [P] [US1] mini-lessons ec2, elb, files, conn, vpc, mon"
Task: "T024 [P] [US1] mini-lessons cost, dr, ebs, cont, sgnacl, wa, iac, infra"
# poi T024b (unione in learn.json)
```

## Parallel Example: User Story 5

```text
Task: "T042 [P] [US5] Style the glossary in public/styles.css"
Task: "T043 [P] [US5] Create tests/glossary_test.py"
```

## Implementation Strategy

### MVP First (User Story 1)

1. Phase 1 + Phase 2.
2. Phase 3 (US1) con le mini-lezioni del blocco 1.
3. **STOP e verifica**: validate + `lesson_test.py` + prova in Pratica dal telefono; si può già fare merge (con conferma dell'utente).

### Incremental Delivery

1. MVP US1 → 2. US2 lezioni per argomento → 3. US5 glossario e FAQ (richiesta "sempre disponibile") → 4. US3 revisione/ripasso → 5. US4 confronti → 6. Polish e merge.
Con l'esame a fine dicembre 2026: se il tempo stringe, consegnare US1 + US5 prima, poi US2.

### Blocchi successivi (fuori da questa lista)

Branch separati da ~100 mini-lezioni e ~30 schede ciascuno, fino a 626/626 e a tutti i servizi in scope citati; stessi controlli di T055–T057.
