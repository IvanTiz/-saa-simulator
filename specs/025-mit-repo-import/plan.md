# Implementation Plan: Integrazione dei contenuti open (MIT) del repository SAA-C03

**Branch**: `feature/mit-repo-import` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/025-mit-repo-import/spec.md`

## Summary

Dal repository MIT (commit `85e7e15`) si integra solo ciò che aggiunge valore, con attribuzione e verifica sulla documentazione AWS:
- **Metodo di studio** nel pannello "Pronto all'esame?": percorso dai giorni rimasti, piano del giorno in mattina/pomeriggio/sera con pulsanti verso le modalità, checklist pre-esame salvata (`saa_check`), obiettivo 85%.
- **~30 domande nuove** su circa 20 concetti assenti dalla banca (id riservati `q-0901`+), con mini-lezione.
- **9 laboratori interattivi** (funzioni pure in `labs.js`, casi di prova verificati).
- **Schemi** SVG per i 6 argomenti senza schema.
- **~30 flashcard** (concetti nuovi e mnemoniche).
- **≥ 40 pattern d'esame** nel glossario.
- **Crediti MIT** (`CREDITS.md`, `public/credits.txt`) e provenienza su ogni elemento.

## Technical Context

**Language/Version**: JavaScript ES2020 (moduli ES, nessun build), Python 3 per strumenti e test, Node (già sul PC) per i test unitari dei laboratori

**Primary Dependencies**: nessuna a runtime; Playwright (test)

**Storage**: `bank.json`, `cards.json`, `learn.json` (`patterns`), `diagrams.js`; nuova chiave `localStorage` `saa_check` (in `PDEF`)

**Testing**: validate, lesson_stamp, compare_bank, check_refs; `tests/labs_unit.mjs`; Playwright nuovi `plan_test.py`, `labs_test.py` + esistenti (progress, lesson, glossary aggiornati)

**Target Platform**: browser mobile e desktop, PWA offline, GitHub Pages (pubblica `public/`)

**Project Type**: single-page web app statica

**Performance Goals**: nessun impatto sull'avvio; i laboratori calcolano in memoria

**Constraints**: MIT (avviso nei crediti, anche nel sito pubblicato), fonti AWS, regola dei 3 mesi, servizi chiusi mai consigliati, mini-lezioni obbligatorie, 360 px / 44 px / temi, nessuna libreria esterna (no Mermaid)

**Scale/Scope**: ~30 domande, ~30 carte, ≥ 40 pattern, 6 schemi, 9 laboratori, pannello di prontezza esteso

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Costituzione spec-kit vuota: valgono le regole di `CLAUDE.md`.

| Regola | Come la rispetta il piano | Esito |
|---|---|---|
| Fonti ufficiali, 3 mesi, servizi dismessi | Ogni elemento importato riverificato e con `refs`; servizi ritirati del repository esclusi (research R3); Snowball mai consigliato nel laboratorio | ✅ |
| Materiale protetto | Il repository è MIT: riuso con avviso; testi solo adattati, `CREDITS.md` + `public/credits.txt`; esclusi `exam-reviews/` e il PDF incluso | ✅ |
| Id stabili | Domande `q-0901`+ (blocco riservato), carte `c-129`+, pattern `p-NNN` | ✅ |
| Dati utente | `saa_check` aggiunta a `PDEF` e `parseProg()`; `format` invariato; file senza la chiave valido | ✅ |
| Lingua | Domande, pattern (req/arch), etichette degli schemi, regole in inglese; spiegazioni, trappole, interfaccia in italiano | ✅ |
| Mobile first, colori, PWA | Nuovi controlli ≥ 44 px; `labs.js` aggiunto a `SHELL` con `VERSION` `saa-v5` | ✅ |
| Prima di consegnare | Tutti i comandi di [quickstart.md](quickstart.md) | ✅ |

Nessuna violazione.

## Project Structure

### Documentation (this feature)

```text
specs/025-mit-repo-import/
├── spec.md · plan.md · research.md · data-model.md · quickstart.md
├── contracts/ui.md
├── report.md            # esaminati / importati / scartati (implementazione)
├── checklists/requirements.md
└── tasks.md
```

### Source Code (repository root)

```text
CREDITS.md                 # NUOVO: MIT del repository, commit, elenco dei derivati
public/
├── credits.txt            # NUOVO: copia pubblica dei crediti
├── labs.js                # NUOVO: 9 laboratori (funzioni pure + rendering)
├── app.js                 # pannello di prontezza esteso, saa_check, provenienza, sezione Laboratori, sotto-scheda Pattern
├── learn.js               # rendering pattern + export Markdown; riga di provenienza
├── learn.json             # patterns, "how" dei 6 argomenti, mini-lezioni delle domande nuove
├── diagrams.js            # 6 schemi nuovi
├── bank.json · cards.json # domande q-09xx e carte nuove con origin
├── index.html · styles.css · sw.js (SHELL + labs.js, VERSION saa-v5)
tools/
├── validate.py            # origin su domande e carte
└── learn_check.py         # sezione patterns
tests/
├── lab_cases.json · labs_unit.mjs   # NUOVI
├── plan_test.py · labs_test.py      # NUOVI
└── progress_test.py · lesson_test.py · glossary_test.py · pwa_test.py   # aggiornati
```

**Structure Decision**: stessa app statica; un modulo nuovo (`labs.js`), una chiave di progresso nuova, dati nei file esistenti.

## Phases

- **Phase 0 — Research**: [research.md](research.md).
- **Phase 1 — Design**: [data-model.md](data-model.md), [contracts/ui.md](contracts/ui.md), [quickstart.md](quickstart.md).
- **Phase 2 — Tasks**, ordine suggerito per priorità: crediti e provenienza → metodo di studio (US5) → domande nuove (US1) → laboratori (US6) → schemi (US3) e flashcard (US2) → pattern (US4) → report, documenti, test, commit.

## Complexity Tracking

Nessuna violazione da giustificare.
