# Implementation Plan: Tipi di domanda e domande sulle lacune

**Branch**: `feature/question-types` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/024-question-types-gaps/spec.md`

## Summary

Ogni domanda della banca riceve un **tipo di ragionamento** (`kind`, 6 valori) e un **qualificatore** (`qual`, 7 valori); l'app offre pratica filtrata per tipo, mostra tipo e qualificatore dopo la correzione e una sezione "Tipi di domanda" in home con le percentuali (dai progressi esistenti). La banca ammette le **"Choose three"**. Un'analisi locale dei set Tutorials Dojo (solo numeri e nomi di concetti, [research.md](research.md)) produce un **report** e un elenco di **lacune**; il blocco 1 aggiunge ~80 domande **originali** con mini-lezione, verificate da un controllo di originalità eseguito solo sul PC dell'utente.

## Technical Context

**Language/Version**: JavaScript ES2020 (moduli ES, nessun build), Python 3 per strumenti e test

**Primary Dependencies**: nessuna a runtime; Playwright (test); `pdftotext` (poppler, già sul PC dell'utente) per l'analisi locale dei PDF

**Storage**: `bank.json` (2 campi nuovi per domanda), `learn.json` (mini-lezioni delle domande nuove); nessuna nuova chiave di `localStorage`

**Testing**: `validate.py`, `compare_bank.py`, `check_refs.py`, `lesson_stamp.py`, nuovi `classify.py`, `originality.py` (locale); Playwright: nuovo `tests/types_test.py` + tutti gli esistenti

**Target Platform**: browser mobile e desktop, PWA offline, GitHub Pages

**Project Type**: single-page web app statica

**Performance Goals**: nessun impatto sull'avvio (filtri e statistiche calcolati in memoria su ~700 domande)

**Constraints**: copyright dei set TD (mai testo nel repository), regole della banca (fonti, 3 mesi, servizi dismessi, R1–R4, id mai riusati), mini-lezione obbligatoria da `q-0627`, pesi per dominio, 360 px / 44 px / temi

**Scale/Scope**: 626 domande da classificare; ~80 domande nuove + ~80 mini-lezioni nel blocco 1; ~20 lacune ad alta priorità

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Costituzione spec-kit ancora vuota: valgono le regole di `CLAUDE.md`.

| Regola | Come la rispetta il piano | Esito |
|---|---|---|
| Materiale protetto (dispensa) mai nel repository | Estesa ai set TD: testo solo nello scratchpad/temp, report con soli numeri e nomi; `originality.py` blocca copie e parafrasi strette | ✅ |
| Fonti ufficiali, regola dei 3 mesi, servizi dismessi | Ogni domanda nuova con `refs` verificati da `check_refs.py`; Data Transfer Terminal è GA da dic. 2024 (> 3 mesi); servizi chiusi (Snowball Edge…) mai come risposta | ✅ |
| Id stabili, mai riusati | Domande nuove dal prossimo id libero (`q-0627`…) | ✅ |
| Lingua | Domande in inglese; etichette dei tipi in italiano, qualificatori in inglese | ✅ |
| Dati utente | Nessuna chiave nuova, `PDEF` invariato; statistiche da `saa_q` | ✅ |
| Mobile first, colori con fallback | Nuovi controlli ≥ 44 px, stili con variabili esistenti; `types_test.py` a 360 px | ✅ |
| Prima di consegnare | Tutti i comandi in [quickstart.md](quickstart.md) | ✅ |

Nessuna violazione. Fonte AWS: Official Study Guide 1ª ed. (2017, SAA-C00), solo per formati e tipi, mai per i fatti (research R3b); il PDF delle domande d'esempio SAA-C03 è facoltativo.

## Project Structure

### Documentation (this feature)

```text
specs/024-question-types-gaps/
├── spec.md · plan.md · research.md · data-model.md · quickstart.md
├── contracts/ui.md · contracts/tools.md
├── report.md            # report di confronto + lacune (solo numeri e concetti), creato in implementazione
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
public/
├── bank.json        # + kind, qual su ogni domanda; ~80 domande nuove (anche "Choose three")
├── learn.json       # mini-lezioni delle domande nuove
├── app.js           # filtro #pKind, tag tipo/qualificatore dopo la verifica, "Choose N", sezione home "Tipi di domanda"
├── index.html       # select #pKind, contenitore #kinds in home
└── styles.css       # eventuali ritocchi
tools/
├── validate.py      # kind/qual, regole Choose two/three, distribuzioni
├── pdftext.py       # NUOVO: estrazione del testo dei PDF in una cartella temporanea fuori dal repository
├── classify.py      # NUOVO: proposta e distribuzione di kind/qual
├── td_report.py     # NUOVO (locale): numeri dai set TD
└── originality.py   # NUOVO (locale): controllo di originalità
tests/
└── types_test.py    # NUOVO
docs/ SPEC.md, QUESTION-GUIDE.md (tipi, qualificatori, Choose three, originalità), specs/024-…; CLAUDE.md
```

**Structure Decision**: stessa app statica; due campi nella banca, tre strumenti Python, un test.

## Phases

- **Phase 0 — Research**: [research.md](research.md) (profilo TD vs banca, lacune, esempi AWS, campi, classificazione, Choose three, originalità, statistiche, volume).
- **Phase 1 — Design**: [data-model.md](data-model.md), [contracts/ui.md](contracts/ui.md), [contracts/tools.md](contracts/tools.md), [quickstart.md](quickstart.md).
- **Phase 2 — Tasks** (ordine suggerito): validazione + `classify.py` → classificazione delle 626 domande → app (filtro, tag, Choose N, home) + `types_test.py` → `td_report.py`, `originality.py`, `report.md` → domande nuove a gruppi per area di lacuna (con mini-lezioni, originalità, fonti) → calibrazione (P3) → documenti, test, commit.

## Complexity Tracking

Nessuna violazione da giustificare.
