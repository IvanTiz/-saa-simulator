---
description: "Task list for spec 026 — Copertura della exam guide ufficiale SAA-C03"
---

# Tasks: Copertura della exam guide ufficiale SAA-C03

**Input**: Design documents from `specs/026-exam-guide-coverage/`

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/ui.md, quickstart.md, audit.md

**Tests**: richiesti (CLAUDE.md + quickstart.md): nuovo `tests/tasks_test.py`; aggiornato `tests/pwa_test.py`; tutti gli altri test devono restare verdi.

**Organization**: fasi per user story in ordine di priorità: US1 domande (P1, prima per la scadenza d'esame), US2 task su ogni domanda e report (P2), US3 pratica e prontezza per task (P2, dopo US2), US4 glossario e flashcard (P3).

## Format: `[ID] [P?] [Story] Description`

- **[P]**: parallelizzabile (file diversi, nessuna dipendenza da task incompiuti)
- **[Story]**: US1 domande · US2 task e report · US3 pratica e prontezza per task · US4 glossario e flashcard

## Regole comuni (task di contenuto)

- Fonti: solo la versione **inglese** della exam guide e della documentazione AWS (docs.aws.amazon.com, aws.amazon.com); regola dei 3 mesi; servizi in `RETIRED` o eccezioni di `guide.json` mai come risposta giusta (research R4).
- Domande secondo `docs/QUESTION-GUIDE.md` (R1–R4), nomi brevi ufficiali della pagina "service mentions", `kind`/`qual` (spec 024), `task` (data-model.md Question.task), mini-lezione in `public/learn.json` (spec 023), `tools/originality.py` → OK, nessun testo di terzi.
- Dopo ogni task di contenuto: `python3 tools/validate.py` → OK senza WARN; `python3 tools/lesson_stamp.py` sulle mini-lezioni nuove; `python3 tools/check_refs.py` sui refs nuovi.
- Id: domande da `q-0925` (il prossimo libero lo stampa `validate.py`), flashcard dal prossimo `c-NNN` libero.

---

## Phase 1: Setup

- [X] T001 Add `"Proton"` to `RETIRED` in `tools/validate.py` with a comment citing the end of support on 2026-10-07 (research R4; data-model.md "Retired list")
- [X] T002 Create `public/guide.json` per data-model.md "Guide catalogue": `source` and `read` (Guide.source, Guide.read), the 14 `tasks` with official English titles from the English domain pages (Guide.tasks), the `concepts` of audit.md table 3 with the regexes of the audit script reviewed (Guide.concepts), and the full English in-scope list as `services` with `status` from research R4 and `why` for every exception: Data Pipeline, Snow Family, Application Discovery Service, VMware Cloud on AWS, Proton, AWS Auto Scaling scaling plans (Guide.services)

---

## Phase 2: Foundational (blocking)

- [X] T003 In `tools/validate.py` load `public/guide.json` and check it against data-model.md "Guide catalogue" (14 tasks, Guide.tasks domain = first digit of id, unique concept ids, Guide.concepts task exists, regexes compile, Guide.services `why` required when `status` is `exception`); accept `task` as an OPTIONAL question field checked against data-model.md Question.task (exists in guide.json, same domain) when present
- [X] T004 In `tools/validate.py` print the coverage report of research R3 as information lines only (questions per task, concepts below `min`, `active` services with no correct answer), so it measures the starting point without warnings; record the starting numbers in `specs/026-exam-guide-coverage/audit.md` section "Misura di partenza"

**Checkpoint**: `validate.py` → OK, il report mostra i deficit di audit.md.

---

## Phase 3: User Story 1 - Domande sui concetti e servizi scoperti (Priority: P1) 🎯 MVP

**Goal**: ogni concetto di `guide.json` con almeno 3 domande, ogni servizio `active` con almeno 1 risposta giusta, domini a ~30/26/24/20 (research R5).

**Independent Test**: il report di copertura non elenca concetti sotto soglia né servizi attivi senza risposta; le domande nuove compaiono nella pratica del loro argomento con spiegazione, fonti e mini-lezione.

- [X] T005 [US1] Before writing, confirm the status of Amazon Detective and AWS Cost and Usage Report (vs Data Exports / CUR 2.0) on English AWS docs and update `public/guide.json` services and `specs/026-exam-guide-coverage/research.md` R4
- [X] T006 [US1] Write the Domain 2 block (done: 12 questions q-0925–q-0936, because fan-out, SNS filters, Step Functions and RDS Proxy were already covered by 3–6 questions each; planned: 16 questions: SNS→SQS fan-out ×2, event-driven/Step Functions, pilot light ×2, warm standby, multi-site active-active ×2, X-Ray ×2, single point of failure, Polly, Translate or Comprehend, AWS Health Dashboard, Amazon Managed Grafana, one more to reach 16 per research R5) in `public/bank.json` with `task` 2.1/2.2 (data-model.md Question.task) and mini-lessons in `public/learn.json`; validate, stamp, originality, check_refs
- [X] T007 [US1] Write the Domain 4 block (done: 12 questions q-0937–q-0948, storage auto scaling ×3 instead of a columnar question, already at minimum; planned: 13 questions: Requester Pays ×2, storage auto scaling ×2, consolidated billing ×2, EC2 hibernation, Gateway Load Balancer ×2, NAT instance vs NAT gateway ×2, shared vs per-AZ NAT gateway, columnar/time-series format for cost) in `public/bank.json` with `task` 4.1–4.4 and mini-lessons in `public/learn.json`; validate, stamp, originality, check_refs
- [X] T008 [US1] Write the Domain 1 block (done: 10 questions q-0949–q-0958; DDoS and Artifact were already at minimum; planned: 13 questions: shared responsibility model ×3, permissions boundary, ABAC ×2, STS role switching / cross-account, DDoS with Shield Advanced, SQL injection with AWS WAF, ACM certificate renewal, AWS Artifact, AWS CLI with MFA, one more to reach 13) in `public/bank.json` with `task` 1.1–1.3 and mini-lessons in `public/learn.json`; validate, stamp, originality, check_refs
- [X] T009 [US1] Write the Domain 3 block (done: 6 questions q-0959–q-0964, EKS Distro written as q-0964; planned: 4 questions: Lambda memory sizing, AWS Batch, DAX, heterogeneous migration with DMS + SCT; Amazon EKS Distro only if a plausible exam scenario exists, otherwise mark it `exception` with `why` in `public/guide.json`) in `public/bank.json` with `task` 3.x and mini-lessons in `public/learn.json`; validate, stamp, originality, check_refs
- [X] T010 [US1] Check that domain weights are within ±2 of 30/26/24/20 and that no new question duplicates an existing one (same concept, same correct service, similar scenario); fix the coverage regexes in `public/guide.json` where a false positive/negative shows up; update `specs/026-exam-guide-coverage/audit.md` with the new counts

**Checkpoint**: US1 completa → rilascio intermedio possibile (merge + push solo con il sì dell'utente).

---

## Phase 4: User Story 2 - Ogni domanda collegata al suo task statement (Priority: P2)

**Goal**: `task` obbligatorio e coerente su tutte le domande; report di copertura con avvisi.

**Independent Test**: una domanda senza `task` o con un task di un altro dominio fa fallire `validate.py`; il report elenca i 14 task con il loro numero di domande.

- [ ] T011 [P] [US2] Create `tools/tasks.py` with the default task per (domain, topic) and the keyword overrides of research R2, plus `propose_task(q)` and `task_signals(q)`
- [ ] T012 [US2] Add `--tasks` to `tools/classify.py`: propose `task` for questions without it using `tools/tasks.py`, write them to `public/bank.json`, and list the uncertain ones (overrides in conflict with the default) for manual review
- [ ] T013 [US2] Run the proposal on all existing questions (q-0001 … q-0924), review the uncertain list by hand and correct `task` in `public/bank.json`; `python3 tools/compare_bank.py main` → OK (data-model.md Question.task)
- [ ] T014 [US2] Make `task` REQUIRED in `tools/validate.py` (data-model.md Question.task) and turn the coverage report of T004 into warnings: task with fewer than 15 questions, concept below `min`, `active` service without a correct answer (research R3); `validate.py` → OK without WARN

**Checkpoint**: tutte le domande hanno il task; copertura misurata a ogni validazione.

---

## Phase 5: User Story 3 - Pratica e prontezza per task statement (Priority: P2)

**Goal**: filtro per task nella pratica e sezione "Task della guida" nelle statistiche e nel pannello di prontezza (contracts/ui.md).

**Independent Test**: scegliendo "4.4" la pratica propone solo domande 4.4; con `saa_q` precaricato la sezione mostra le percentuali e il pulsante sul task più debole.

- [ ] T015 [US3] In `public/app.js` load `guide.json` at startup together with the other JSON files (Guide.tasks titles only are used by the app); in `public/index.html` add `<select id="pTask">` after `pKind` per contracts/ui.md "Filtro Task" (optgroup per domain, domain sync both ways)
- [ ] T016 [US3] In `public/app.js` extend `startPrac()` to filter by `task`; add the `#tasks` block in the statistics (rows from `saa_q` with ≥ 5 answers, `data-task` button on the weakest task with ≥ 10 answers under 70%) and the click handler, unreachable during an exam/sprint; add `<div class="hist" id="tasks"></div>` in `public/index.html`; no new `localStorage` key (data-model.md "Statistica per task")
- [ ] T017 [US3] In `ready()` of `public/app.js` use the weakest task (action `task:{id}`) for the targeted practice item of the day plan when it exists, else keep the weakest topic (contracts/ui.md)
- [ ] T018 [US3] In `public/sw.js` add `guide.json` to `SHELL` and set `VERSION` to `saa-v6`; update `tests/pwa_test.py` for the new file and version
- [ ] T019 [P] [US3] Create `tests/tasks_test.py` with the 5 checks of quickstart.md (360 px, light and dark, touch, offline)
- [ ] T020 [US3] Styles in `public/styles.css` only if needed (option text truncation, 44 px select); run `tests/smoke_test.py`, `tests/types_test.py`, `tests/ready_test.py`, `tests/tasks_test.py`

**Checkpoint**: pratica per task e statistiche per task funzionanti dal telefono.

---

## Phase 6: User Story 4 - Glossario e flashcard per i servizi in scope mancanti (Priority: P3)

**Goal**: ogni servizio `active` della tabella 4 di audit.md ha una scheda del glossario e almeno una flashcard.

**Independent Test**: per ognuno dei servizi della tabella 4 attivi esiste la scheda (`learn.json` glossary) e una carta in `cards.json`; validazione senza avvisi.

- [ ] T021 [US4] Add glossary cards in `public/learn.json` (same schema as spec 023) for the `active` services of audit.md table 4 that have none (Polly, Translate, Comprehend, Lex, Textract, Transcribe, Rekognition, SageMaker AI, Managed Grafana, Managed Service for Prometheus, Health Dashboard, Firewall Manager, Client VPN, Kinesis Video Streams, License Manager, Detective, Artifact, Cost and Usage Report, Batch, EKS Distro if active); add a "confused" glossary entry for AWS Auto Scaling scaling plans only as a note in the EC2 Auto Scaling card; validate, check_refs
- [ ] T022 [US4] Add at least one requirement → service flashcard per service of T021 in `public/cards.json` (next free `c-NNN`); validate; run `tests/flashcard_test.py` and `tests/glossary_test.py`

---

## Phase 7: Polish & Cross-Cutting

- [ ] T023 [P] Update `CLAUDE.md` (structure: `guide.json`, `tools/tasks.py`, `tests/tasks_test.py`; rule: every question has `task`; English exam guide only; command list), `docs/SPEC.md` (field `task`, practice per task, "Task della guida") and `docs/QUESTION-GUIDE.md` (how to choose the task, coverage report)
- [ ] T024 Run the full quickstart.md: `validate.py` (OK, no WARN), `classify.py --tasks` (0 to propose), `compare_bank.py main`, `check_refs.py`, `lesson_stamp.py`, `originality.py`, and all Playwright tests (`smoke`, `migration`, `pwa`, `progress`, `exam`, `sync`, `study`, `ready`, `flashcard`, `timing`, `lesson`, `glossary`, `types`, `tasks`)
- [ ] T025 Manual check from the phone viewport: a full exam (65 questions, timer, submit) and a practice on one task; update `specs/026-exam-guide-coverage/audit.md` with the final coverage numbers; commit (merge/push only with the user's yes)

---

## Dependencies & Execution Order

- **Setup (T001–T002)** → **Foundational (T003–T004)** → tutte le storie.
- **US1 (T005–T010)**: dopo la fase 2; i blocchi T006–T009 sono in sequenza (stesso `bank.json` e `learn.json`).
- **US2 (T011–T014)**: dopo la fase 2; T013 dopo T012 e dopo US1 (classifica anche le domande nuove, che hanno già `task`); T014 dopo T013.
- **US3 (T015–T020)**: dopo US2 (serve `task` su ogni domanda).
- **US4 (T021–T022)**: dopo T005 (stato dei servizi); indipendente da US2/US3.
- **Polish (T023–T025)**: alla fine.

### Parallel Opportunities

- T011 (`tools/tasks.py`) in parallelo con i blocchi di US1.
- T019 (`tests/tasks_test.py`) in parallelo con T015–T017.
- T023 (documenti) in parallelo con T024.
- US4 in parallelo con US3 (file diversi: `learn.json`/`cards.json` contro `app.js`/`index.html`), ma non con US1 (`learn.json` condiviso).

## Parallel Example: User Story 2 e 1

```text
Task: "T011 [P] [US2] Create tools/tasks.py"
Task: "T007 [US1] Write the Domain 4 block in public/bank.json"
```

## Implementation Strategy

1. **MVP**: Phase 1–2 + **US1** (domande nuove): il valore per l'esame di fine dicembre; dopo T010 rilascio possibile con il sì dell'utente.
2. **US2**: task su ogni domanda e copertura come controllo permanente.
3. **US3**: pratica e prontezza per task dal telefono.
4. **US4** e Polish.
