# Implementation Plan: Spiegazione di studio completa e pulizia dei servizi fuori scope

**Branch**: `feature/study-explanations` | **Date**: 2026-12-12 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/027-study-explanations/spec.md`

## Summary

Quattro risultati, in ordine di valore per l'esame di fine dicembre:

1. **Banca pulita e verificata (US1)**:
   - l'elenco fuori scope della guida inglese entra in `guide.json` e viene controllato da `validate.py` (errore per una risposta giusta, avviso per un distrattore);
   - 6 domande vengono sostituite da domande nuove a partire da `q-0965`;
   - 5 distrattori vengono cambiati;
   - verifico tutte le domande rispondendo senza vedere la soluzione e annoto l'esito in `verification.md`.
2. **Capire la domanda (US2)**:
   - dopo la risposta compare la riga `Dominio · Pilastro · Task`; il pilastro si calcola dal dominio;
   - compaiono anche i chip dei **pattern d'esame**, dal nuovo campo `pat`, proposto da `tools/patterns.py` e rivisto a mano;
   - si aggiungono pattern nuovi fino a coprire almeno l'80% delle domande.
3. **Spiegazione di studio (US3)**:
   - un JSON strutturato per ogni domanda in `public/study/`, scaricato al tocco e poi disponibile offline;
   - le opzioni sono citate con segnaposto, così le lettere corrispondono a quelle mescolate della sessione;
   - si apre nel foglio esistente con il nuovo modulo `study.js`;
   - le sezioni seguono l'esempio dell'utente, senza flashcard.
4. **Manutenzione (US4)**: `study_check.py` controlla struttura e avanzamento, `study_stamp.py` gestisce le impronte; le spiegazioni si scrivono a blocchi per argomento.

## Technical Context

**Language/Version**: JavaScript ES2020 (moduli ES, nessun build); Python 3 per strumenti e test

**Primary Dependencies**: nessuna a runtime; Playwright per i test

**Storage**:
- `guide.json`: nuova chiave `outscope`;
- `bank.json`: campo `pat`, 6 domande cancellate e 6 nuove;
- `learn.json`: pattern nuovi, mini-lezioni delle sostitute;
- **nuovo** `public/study/q-NNNN.json` + `index.json`;
- `localStorage` invariato.

**Testing**:
- `validate.py`, con i nuovi `study_check.py` e i controlli fuori scope in `guide_check.py`;
- `study_stamp.py`, `patterns.py`, `compare_bank.py`, `check_refs.py` (esteso a `study/`), `originality.py`, `lesson_stamp.py`;
- Playwright: nuovo `study_expl_test.py`, `pwa_test.py` aggiornato, suite esistente.

**Target Platform**: browser mobile e desktop, PWA offline, GitHub Pages (`public/`)

**Project Type**: single-page web app statica

**Performance Goals**:
- avvio: un solo fetch in più (`study/index.json`, circa 10 KB), meno del 5% del primo download;
- spiegazione: circa 6 KB per tocco, aperta in meno di 1 s su una rete mobile.

**Constraints**:
- solo documentazione inglese AWS e guida inglese; regola dei 3 mesi;
- nessun servizio dismesso o fuori scope come soluzione;
- originalità delle domande nuove; id mai riusati;
- 360 px, 44 px, temi chiaro e scuro con fallback dei colori;
- lettere delle opzioni coerenti con la sessione mescolata.

**Scale/Scope**:
- 764 domande da verificare;
- 6 domande sostitutive;
- circa 50–70 pattern nuovi;
- circa 764 spiegazioni da ~6.000 caratteri (~4,5 MB in tutto, su 20–30 sessioni);
- 1 modulo JS, 3 strumenti Python, 1 test Playwright.

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

La costituzione spec-kit è vuota: valgono le regole di `CLAUDE.md`.

| Regola | Come la rispetta il piano | Esito |
|---|---|---|
| Fonti ufficiali, 3 mesi, servizi dismessi | Verifica sulla doc AWS inglese (research R3); fuori scope da pagina inglese (R1); `RETIRED` e `outscope` controllati sulle risposte giuste | ✅ |
| Materiale protetto | Nessun testo di terzi; `originality.py` sulle 6 sostitute; spiegazioni scritte da zero | ✅ |
| Id stabili | Sostitute da `q-0965`; id cancellati mai riusati; `compare_bank.py` OK sulle domande rimaste | ✅ |
| Dati utente | Nessuna chiave nuova; id cancellati già filtrati da `BY_ID` (R2); test dedicato | ✅ |
| Lingua | Quiz in inglese; traduzione solo dentro la spiegazione (scelta dell'utente, che deroga in modo mirato alla regola "domande mai tradotte": la domanda resta in inglese nel quiz); spiegazioni in italiano, keyword e regole in inglese | ✅ (deroga documentata in `CLAUDE.md`) |
| Mobile first, colori, PWA | Foglio esistente, `<details>` ≥ 44 px, tabelle in `.tw` scorrevoli; `study/index.json` in `SHELL`, `VERSION` `saa-v8`; spiegazioni in cache al primo uso | ✅ |
| Prima di consegnare | Comandi di [quickstart.md](quickstart.md) e suite completa | ✅ |

Nessuna violazione. Ricontrollo dopo la fase 1: invariato.

## Project Structure

### Documentation (this feature)

```text
specs/027-study-explanations/
├── spec.md · plan.md · research.md · data-model.md · quickstart.md
├── verification.md            # registro della verifica (riempito durante US1)
├── contracts/ui.md
├── checklists/requirements.md
└── tasks.md                   # /speckit-tasks
```

### Source Code (repository root)

```text
public/
├── study/                 # NUOVO: q-NNNN.json (uno per domanda) + index.json
├── study.js               # NUOVO: studyHTML(q, it, S, L), solo rendering
├── app.js                 # riga di classificazione, chip pattern, pulsante data-study, fetch e cache, indice
├── learn.js               # scheda di un singolo pattern (riuso di patListHTML)
├── guide.json             # outscope
├── bank.json              # pat; 6 cancellate, 6 nuove (q-0965…); 5 distrattori cambiati
├── learn.json             # pattern nuovi; mini-lezioni delle sostitute; tolte quelle cancellate
├── styles.css             # .cls, .chip, .tw, pre nel foglio, details/summary ≥ 44 px
├── index.html             # nessun cambiamento atteso
└── sw.js                  # SHELL + study.js, study/index.json; VERSION saa-v8
tools/
├── study_check.py         # NUOVO: schema, avanzamento, --index
├── study_stamp.py         # NUOVO: impronte delle spiegazioni
├── patterns.py            # NUOVO: --propose
├── guide_check.py         # controllo outscope
├── validate.py            # chiama study_check; pat; prossimo id
└── check_refs.py          # legge anche public/study/*.json
tests/
├── study_expl_test.py     # NUOVO
└── pwa_test.py            # SHELL aggiornata
docs/SPEC.md · docs/QUESTION-GUIDE.md · CLAUDE.md
```

**Structure Decision**: stessa app statica, con:
- una cartella dati nuova a caricamento pigro;
- un modulo di rendering nuovo, separato perché il renderer della spiegazione è grande e sta fuori dal percorso di avvio (si importa al primo tocco con `import()` dinamico);
- tre strumenti nuovi, costruiti come quelli delle mini-lezioni.

## Phases

- **Phase 0 — Research**: [research.md](research.md)
  - R1 elenco fuori scope
  - R2 sostitute e distrattori
  - R3 verifica
  - R4 pilastro
  - R5 pattern
  - R6 storage
  - R7 formato e segnaposto
  - R8 UI
  - R9 controlli
  - R10 scrittura a blocchi
- **Phase 1 — Design**: [data-model.md](data-model.md), [contracts/ui.md](contracts/ui.md), [quickstart.md](quickstart.md).
- **Phase 2 — Tasks**, nell'ordine della scadenza d'esame:
  1. **US1-a**: `outscope` in `guide.json` e controllo in validazione (all'inizio solo report); sostitute con mini-lezione; distrattori; test delle domande cancellate. → **rilascio possibile**
  2. **US1-b**: verifica di tutta la banca per argomento, con registro e correzioni.
  3. **US2**: `patterns.py`, pattern nuovi, campo `pat`, riga di classificazione e chip. → **rilascio possibile**
  4. **US4 + US3 infrastruttura**: `study_check.py`, `study_stamp.py`, `study.js`, pulsante, foglio, service worker, `study_expl_test.py`, con le prime spiegazioni (le 6 sostitute e un argomento). → **rilascio possibile**
  5. **US3 contenuti**: spiegazioni a blocchi per argomento (dopo la verifica di quell'argomento), un commit per argomento, rilasci periodici con il sì dell'utente.
  6. Documentazione (`CLAUDE.md` con la deroga sulla traduzione e i comandi nuovi, `docs/SPEC.md`, `docs/QUESTION-GUIDE.md`), suite completa, commit.

## Complexity Tracking

| Scelta | Perché serve | Alternativa più semplice scartata perché |
|---|---|---|
| Un file JSON per domanda (~764 file) | Download minimo per tocco e cache offline per domanda (SC-005, SC-006) | Un unico file da 4,5 MB raddoppierebbe il primo download sul telefono |
| Segnaposto `{i}` invece delle lettere | Le opzioni sono mescolate a ogni sessione | Lettere fisse sarebbero sbagliate in quasi tutte le sessioni |
