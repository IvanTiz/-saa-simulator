# Implementation Plan: Esame della settimana finale

**Branch**: `feature/final-week-exam` | **Date**: 2026-12-16 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/028-final-week-exam/spec.md`

## Summary

Una terza modalità a tempo accanto a Esame completo e Sprint: **Esame finale**, 65 domande con le quote 20/17/15/13, scelte per dominio da quattro fonti in ordine (ripasso ≤ 40%, punti deboli ≤ 30%, mai viste, altre) e poi mescolate. Il piano:
- composizione in un **modulo puro nuovo** `public/final.js` (`composeFinal`), provato in Node con 100 composizioni (research R1, R2);
- in `app.js` il finale è un esame (`mode: "exam"`) con `kind: "final"`: timer, revisione, ripresa, blocco delle lezioni e `track()` restano quelli di oggi; la **fonte** di ogni domanda vive solo in `saa_exam` (non esportato), quindi nessun cambio al formato dei progressi (R4);
- **risultato per fonte** (`#srcs`), storico "Finale" che conta come esame nel pannello di prontezza (R5, R7);
- **evidenza** del pulsante e voce del piano nella settimana finale (R6).

## Technical Context

**Language/Version**: JavaScript ES2020 (moduli ES, nessun build), Python 3 per strumenti e test, Node per il test unitario

**Primary Dependencies**: nessuna a runtime; Playwright (test)

**Storage**: `localStorage` invariato nelle chiavi esportate; `saa_exam` (locale, non esportato) acquista `k: "final"` e il campo `s` per item

**Testing**: nuovo `tests/final_unit.mjs` (Node) e `tests/final_test.py` (Playwright); `pwa_test.py` aggiornato; suite completa di `CLAUDE.md`

**Target Platform**: browser mobile e desktop, PWA offline, GitHub Pages (`public/`)

**Project Type**: single-page web app statica

**Performance Goals**: composizione in memoria su 764 domande, istantanea; un file JS in più nella cache del service worker

**Constraints**: 360 px / 44 px / temi chiaro e scuro; interfaccia in italiano; un solo esame o sprint in corso; esame dell'utente a fine dicembre 2026 → funzione piccola, pronta in pochi giorni

**Scale/Scope**: 1 modulo nuovo (~60 righe), ~40 righe in `app.js`, 1 pulsante e 1 contenitore in `index.html`, 2 test nuovi

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

Costituzione spec-kit vuota: valgono le regole di `CLAUDE.md`.

| Regola | Come la rispetta il piano | Esito |
|---|---|---|
| Fonti ufficiali, 3 mesi, materiale protetto, servizi dismessi | Nessun contenuto nuovo (A5): solo banca e progressi esistenti | ✅ |
| Id stabili | Domande scelte e salvate per `id`; id sconosciuti in `saa_wrong` ignorati | ✅ |
| Dati utente | Nessuna chiave nuova; `PDEF`, `parseProg()`, `format` invariati; `saa_exam` esteso in modo compatibile (campi opzionali) | ✅ |
| Lingua | Pulsanti, fonti e messaggi in italiano; domande in inglese | ✅ |
| Mobile first, colori | Pulsante nella `.row` esistente (va a capo), barre `.bar` esistenti, nessun colore nuovo | ✅ |
| PWA | `final.js` in `SHELL`, `VERSION` → `saa-v9` | ✅ |
| Prima di consegnare | Tutti i comandi di [quickstart.md](quickstart.md) | ✅ |

Nessuna violazione. Ricontrollo dopo la fase 1: invariato. Il punto sui giorni 0–2 è stato deciso dall'utente il 16/12/2026: il piano propone sempre un esame e niente argomenti, con la scheda Domini (research R6 e R9, US4).

## Project Structure

### Documentation (this feature)

```text
specs/028-final-week-exam/
├── spec.md · plan.md · research.md · data-model.md · quickstart.md
├── contracts/ui.md
├── checklists/requirements.md
└── tasks.md             # /speckit-tasks
```

### Source Code (repository root)

```text
public/
├── final.js       # NUOVO: SRC, CAP, composeFinal() (puro)
├── app.js         # startFinal(), kind "final" in build/saveExam/loadExam/resumeCard/finish, #srcs, ready() con "Finale", evidenza
├── index.html     # #goFinal e riga di descrizione nella scheda esame; #srcs nel risultato
├── styles.css     # eventuale ritocco minimo (nessuna regola nuova prevista)
└── sw.js          # SHELL + final.js, VERSION saa-v9
tests/
├── final_unit.mjs # NUOVO: 100 composizioni, quote, unicità, edge case
├── final_test.py  # NUOVO: scenari di quickstart.md
└── pwa_test.py    # final.js in SHELL
docs/specs/028-final-week-exam.md · docs/SPEC.md · CLAUDE.md   # modalità, file e test nuovi
```

**Structure Decision**: stessa app statica; un modulo JS puro in più, come `labs.js` per le regole testabili in Node.

## Phases

- **Phase 0 — Research**: [research.md](research.md) (R1 modulo, R2 algoritmo, R3 punti deboli, R4 stato in corso, R5 storico, R6 piano ed evidenza, R7 risultato, R8 service worker e test).
- **Phase 1 — Design**: [data-model.md](data-model.md), [contracts/ui.md](contracts/ui.md), [quickstart.md](quickstart.md).
- **Phase 2 — Tasks** (ordine):
  1. `final.js` + `final_unit.mjs` (test prima, poi funzione).
  2. **US1** pulsante, `startFinal()`, `kind: "final"` in salvataggio e ripresa, test Playwright degli scenari 2–4.
  3. **US2** `#srcs`, storico "Finale", `ready()`; scenario 5.
  4. **US3** evidenza e voce del piano; scenario 6.
  5. Service worker, documentazione, suite completa, prova a mano, commit.

## Complexity Tracking

Nessuna violazione da giustificare.
