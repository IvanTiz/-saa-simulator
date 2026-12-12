# Implementation Plan: Copertura della exam guide ufficiale SAA-C03

**Branch**: `feature/exam-guide-coverage` | **Date**: 2026-12-12 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/026-exam-guide-coverage/spec.md`

## Summary

L'audit sulla guida inglese ([audit.md](audit.md)) conferma formato e pesi dei domini; mancano il collegamento ai 14 task statement, 29 concetti sotto le 3 domande e 6 servizi in scope attivi mai risposta giusta. Il piano:
- **catalogo della guida** in `public/guide.json` (task, concetti con criterio, servizi con stato), unica fonte per strumenti e app;
- **~46 domande nuove** da `q-0925` sui deficit, distribuite 13/16/4/13 per riportare i domini a 30/26/24/20 (research R5), con mini-lezione;
- campo **`task`** su ogni domanda, proposto da regole (`tools/tasks.py`) e rivisto; **report di copertura** in `validate.py` con errori e avvisi;
- **pratica per task** (`pTask`) e sezione **"Task della guida"** nelle statistiche e nel pannello di prontezza, calcolate da `saa_q` senza chiavi nuove;
- **schede del glossario e flashcard** per i servizi attivi senza scheda;
- **Proton** in `RETIRED` (fine del supporto il 7/10/2026).

## Technical Context

**Language/Version**: JavaScript ES2020 (moduli ES, nessun build), Python 3 per strumenti e test

**Primary Dependencies**: nessuna a runtime; Playwright (test)

**Storage**: `bank.json` (campo `task`, domande nuove), `learn.json` (mini-lezioni, schede), `cards.json`, nuovo `guide.json`; `localStorage` invariato

**Testing**: validate (task, copertura), classify `--tasks`, compare_bank, check_refs, originality, lesson_stamp; Playwright nuovo `tasks_test.py` + esistenti (`pwa_test.py` aggiornato)

**Target Platform**: browser mobile e desktop, PWA offline, GitHub Pages (`public/`)

**Project Type**: single-page web app statica

**Performance Goals**: un fetch in più all'avvio (`guide.json`, pochi KB); statistiche per task in memoria su ~770 domande

**Constraints**: guida e documentazione **solo in inglese**; regola dei 3 mesi; servizi dismessi mai come risposta; mini-lezioni obbligatorie; originalità; 360 px / 44 px / temi; esame a fine dicembre 2026 → domande prima delle funzioni

**Scale/Scope**: ~46 domande, ~10–15 schede del glossario, ~15 flashcard, 1 filtro, 1 sezione di statistiche, 1 test Playwright

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Costituzione spec-kit vuota: valgono le regole di `CLAUDE.md`.

| Regola | Come la rispetta il piano | Esito |
|---|---|---|
| Fonti ufficiali, 3 mesi, servizi dismessi | Guida e doc inglesi; stato di ogni servizio verificato (research R4); Proton in `RETIRED`; scaling plans ed EKS Distro trattati come eccezioni se non scrivibili | ✅ |
| Materiale protetto | Nessun testo di terzi; `originality.py` su ogni domanda nuova | ✅ |
| Id stabili | Domande da `q-0925`; `task` aggiunto senza cambiare id, risposte, dominio, argomento (`compare_bank.py`) | ✅ |
| Dati utente | Nessuna chiave nuova; statistiche da `saa_q`; `PDEF`, `parseProg()`, `format` invariati | ✅ |
| Lingua | Domande, titoli dei task, nomi dei concetti in inglese; interfaccia e mini-lezioni in italiano | ✅ |
| Mobile first, colori, PWA | Nuovo select ≥ 44 px, barre esistenti; `guide.json` in `SHELL`, `VERSION` `saa-v6` | ✅ |
| Prima di consegnare | Tutti i comandi di [quickstart.md](quickstart.md) | ✅ |

Nessuna violazione. Ricontrollo dopo la fase 1: invariato.

## Project Structure

### Documentation (this feature)

```text
specs/026-exam-guide-coverage/
├── spec.md · plan.md · research.md · data-model.md · quickstart.md
├── audit.md             # audit del 12/12/2026 (numeri, fonti, differenze it/en)
├── contracts/ui.md
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
public/
├── guide.json             # NUOVO: task, concetti, servizi della guida inglese
├── bank.json              # campo task su tutte le domande; q-0925+ nuove
├── learn.json             # mini-lezioni delle domande nuove; schede del glossario nuove
├── cards.json             # flashcard dei servizi nuovi
├── app.js                 # pTask, startPrac per task, sezione #tasks, azione task:{id} nel piano
├── index.html · styles.css
└── sw.js                  # SHELL + guide.json, VERSION saa-v6
tools/
├── tasks.py               # NUOVO: regole dominio × argomento + parole chiave
├── classify.py            # --tasks: proposte per le domande senza task
└── validate.py            # task obbligatorio e coerente; report di copertura; RETIRED + Proton
tests/
├── tasks_test.py          # NUOVO
└── pwa_test.py            # guide.json in SHELL
docs/SPEC.md · docs/QUESTION-GUIDE.md · CLAUDE.md   # campo task, guide.json, nuovo test
```

**Structure Decision**: stessa app statica; un file dati nuovo (`guide.json`), un modulo di regole nuovo negli strumenti, nessun modulo JS nuovo.

## Phases

- **Phase 0 — Research**: [research.md](research.md) (R1 catalogo, R2 assegnazione dei task, R3 report, R4 stato dei servizi, R5 blocco di domande, R6 app, R7 nomi).
- **Phase 1 — Design**: [data-model.md](data-model.md), [contracts/ui.md](contracts/ui.md), [quickstart.md](quickstart.md).
- **Phase 2 — Tasks** (ordine per la scadenza d'esame):
  1. `guide.json` e report di copertura in sola lettura (misura di partenza), Proton in `RETIRED`.
  2. **US1** domande nuove per blocchi di dominio (D2, D4, D1, D3), ognuno con mini-lezioni, validazione, originalità, refs; rilascio intermedio possibile con il sì dell'utente.
  3. **US2** `tools/tasks.py`, proposta e revisione dei task, campo obbligatorio, avvisi di copertura attivi.
  4. **US3** filtro e statistiche per task, test Playwright, service worker.
  5. **US4** schede del glossario e flashcard.
  6. Documentazione (`CLAUDE.md`, `docs/SPEC.md`, `docs/QUESTION-GUIDE.md`), tutti i test, commit.

## Complexity Tracking

Nessuna violazione da giustificare.
