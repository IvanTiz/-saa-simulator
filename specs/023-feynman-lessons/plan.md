# Implementation Plan: Lezioni Feynman, glossario e collegamenti dopo ogni risposta

**Branch**: `feature/feynman-lessons` | **Date**: 2026-12-11 | **Spec**: [spec.md](spec.md)

**Input**: Feature specification from `specs/023-feynman-lessons/spec.md`

## Summary

Dopo ogni risposta (Pratica, Ripassa errori, revisione di Esame e Sprint) l'app mostra una **mini-lezione** in 7 sezioni (parole semplici, keyword, requisito, perché la giusta, perché le altre no, regola d'esame, collegamenti) al posto della sola `explanation`; nell'atlante ogni argomento ha una **lezione Feynman** e c'è una raccolta di **tabelle di confronto** tra servizi confondibili.

In più (aggiunta del 2026-12-11) un **Glossario** sempre disponibile (tranne durante Esame/Sprint in corso): una scheda per servizio con lo stesso schema (tipo, sintesi "X → Y", cosa ha, cosa non ha, funzionalità, correlazioni, tips, mapping requisito → servizio → funzionalità, note, fonti), la vista **Sintesi da memorizzare**, una **FAQ** di ragionamento, ricerca e filtri, esportazione **Markdown** e **stampa/PDF**.

Approccio: un nuovo file dati opzionale `public/learn.json` (lezioni di argomento, confronti, mini-lezioni per `id` di domanda, schede del glossario, FAQ), caricato in parallelo come `cards.json`; se manca, l'app funziona come oggi. I collegamenti dalla mini-lezione si aprono in un **pannello sovrapposto** (scheda argomento, confronto, flashcard) che si chiude con un tocco, così la sessione non cambia. `validate.py` controlla struttura, keyword nel testo, una riga per ogni opzione sbagliata, collegamenti esistenti e un'impronta della domanda per scoprire le mini-lezioni superate. Il glossario è una nuova vista `#gl` con una terza scheda nella barra ("Glossario") e un pulsante nella barra della pratica; il Markdown si genera nel browser dai dati (nessun file da mantenere a mano), la stampa usa un foglio `@media print`. Il contenuto si scrive a blocchi: blocco 1 = 22 lezioni + confronti + ≥ 110 mini-lezioni + ≥ 40 schede servizio + ≥ 20 FAQ.

## Technical Context

**Language/Version**: JavaScript ES2020 in moduli ES (nessun build), HTML, CSS; Python 3 per strumenti e test

**Primary Dependencies**: nessuna a runtime; Playwright (solo test, in `.venv` su Windows)

**Storage**: file JSON statici in `public/`; nessuna nuova chiave di `localStorage` (FR-021)

**Testing**: `tools/validate.py`, `tools/check_refs.py`, test Playwright in `tests/` (nuovo `tests/lesson_test.py`)

**Target Platform**: browser mobile (Safari iOS, Chrome Android) e desktop; PWA offline; GitHub Pages

**Project Type**: single-page web app statica (PWA)

**Performance Goals**: avvio non rallentato: `learn.json` non blocca il rendering della home (verificato da `lesson_test.py`: home abilitata anche con `learn.json` ritardato)

**Constraints**: offline (SHELL del service worker), 360 px senza scroll orizzontale, target ≥ 44 px, temi chiaro e scuro con fallback `@supports not`, testi d'interfaccia in italiano, fatti solo da documentazione AWS, regola dei 3 mesi

**Scale/Scope**: 22 lezioni di argomento, ~15 confronti, fino a 626 mini-lezioni (blocco 1: ≥ 110), ~120 schede servizio (blocco 1: ≥ 40), ~40 FAQ (blocco 1: ≥ 20); `learn.json` stimato ~0,25 MB al blocco 1 e ~1,1 MB a copertura completa (≈ 1,2 KB per mini-lezione, ≈ 2 KB per scheda)

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

`.specify/memory/constitution.md` è ancora il modello vuoto: come costituzione valgono le **Regole del progetto** di `CLAUDE.md`.

| Regola (CLAUDE.md) | Come la rispetta il piano | Esito |
|---|---|---|
| Lingua: UI in italiano, contenuti d'esame in inglese | Eccezione decisa dall'utente (spec, "Lingua ibrida"): spiegazioni delle lezioni in italiano, keyword/qualificatori/regole/confronti in inglese; domande e opzioni invariate. Da annotare in CLAUDE.md e QUESTION-GUIDE. | ✅ (eccezione documentata) |
| Fonti ufficiali AWS, mai inventare | Ogni confronto ha `refs`; le mini-lezioni usano i `refs` della domanda; lezioni di argomento usano i link `l` di topics.json; `check_refs.py` esteso a `learn.json` | ✅ |
| Regola dei 3 mesi, servizi dismessi | Stesso elenco `RETIRED` di `validate.py` applicato alle `rule` e ai confronti (avviso se un servizio dismesso appare come risposta in una regola) | ✅ |
| Dispensa protetta da copyright | Lezioni scritte da zero; si citano solo modulo e pagine già in topics.json | ✅ |
| Esame realistico | Glossario e collegamenti non raggiungibili durante Esame/Sprint non consegnati | ✅ |
| Mobile first, ≥ 44 px, nessuno scroll a 360 px | Tabelle con scroll interno al contenitore; pannello a tutta larghezza; verificato da `lesson_test.py` e `smoke_test.py` | ✅ |
| Colori `light-dark()` + fallback | Nuovi stili usano solo variabili esistenti | ✅ |
| Dati utente / `PDEF` / id stabili | Nessuna nuova chiave; mini-lezioni indicizzate per `id` stabile (`q-NNNN`), confronti `k-NNN`, schede del glossario con chiave stabile (slug), FAQ `f-NNN`: mai cambiati né riusati. L'esportazione del glossario contiene solo contenuti pubblici, nessun dato personale | ✅ |
| PWA: file nuovo in `SHELL` + `VERSION` | `learn.json` in `SHELL`, `VERSION` → `saa-v4` | ✅ |
| Prima di consegnare: validate, tutti i test, prova a mano | Quickstart elenca tutti i comandi + `lesson_test.py` | ✅ |

Nessuna violazione: Complexity Tracking non serve.

**Re-check dopo la Phase 1**: il design (data-model, contratti) non introduce dipendenze, build, chiavi di storage né contenuti della dispensa. Gate superato.

## Project Structure

### Documentation (this feature)

```text
specs/023-feynman-lessons/
├── spec.md              # specifica (/speckit-specify)
├── plan.md              # questo file
├── research.md          # Phase 0: decisioni
├── data-model.md        # Phase 1: entità e regole di validazione
├── quickstart.md        # Phase 1: come verificare la feature
├── contracts/
│   ├── learn-json.md    # formato di public/learn.json
│   ├── ui.md            # contratto dell'interfaccia (sezioni, pannello, atlante, glossario)
│   └── export-md.md     # formato del Markdown esportato dal glossario
├── block1.md          # domande e servizi scelti per il blocco 1 (T020, T044)
├── checklists/requirements.md
└── tasks.md             # Phase 2 (/speckit-tasks)
```

### Source Code (repository root)

```text
public/
├── learn.json        # NUOVO: lezioni di argomento, confronti, mini-lezioni
├── learn.js          # (aggiunto in implementazione) rendering di mini-lezioni, lezioni, confronti, glossario ed export Markdown, importato da app.js
├── app.js            # caricamento opzionale di learn.json; expHTML → mini-lezione; pannello; atlante (Lezione, Confronti, copertura); vista Glossario (ricerca, filtri, Sintesi, FAQ, export .md, stampa)
├── index.html        # contenitore del pannello sovrapposto; voce "Confronti" nell'atlante; vista #gl e terza scheda "Glossario"
├── styles.css        # sezione "lezione" e "glossario": sezioni, tabelle con scroll interno, pannello, alberi monospazio, @media print
└── sw.js             # learn.json in SHELL, VERSION saa-v4
tools/
├── validate.py       # controlli su learn.json + copertura per argomento
├── check_refs.py     # include i refs dei confronti e delle lezioni
└── lesson_stamp.py   # NUOVO: aggiorna l'impronta "h" delle mini-lezioni riviste dopo una modifica della domanda
tests/
├── lesson_test.py    # NUOVO: Playwright, 360 px, chiaro e scuro
├── glossary_test.py  # NUOVO: Playwright, glossario, ricerca, disponibilità, export .md, stampa
└── pwa_test.py       # + learn.json nella cache offline
docs/
├── SPEC.md, QUESTION-GUIDE.md   # formato e regole di scrittura delle lezioni
└── specs/023-feynman-lessons.md # sintesi finale, come le spec precedenti
CLAUDE.md             # struttura, comandi, eccezione di lingua
```

**Structure Decision**: resta la single-page app statica senza build; si aggiunge un solo file dati (`learn.json`) e un piccolo strumento Python, seguendo lo schema già usato per `cards.json` (spec 021).

## Phases

- **Phase 0 — Research**: [research.md](research.md) (formato e posizione dei dati, ancoraggio dei distrattori, impronta della domanda, pannello vs navigazione, caricamento, scelta delle domande del blocco 1, limiti di lunghezza).
- **Phase 1 — Design**: [data-model.md](data-model.md), [contracts/learn-json.md](contracts/learn-json.md), [contracts/ui.md](contracts/ui.md), [contracts/export-md.md](contracts/export-md.md), [quickstart.md](quickstart.md).
- **Phase 2 — Tasks** (`/speckit-tasks`), ordine suggerito:
  1. Formato + `validate.py` + `lesson_stamp.py` + `check_refs.py` con un `learn.json` minimo (1 argomento, 1 confronto, 2 mini-lezioni).
  2. App: mini-lezione in `expHTML` (US1), pannello collegamenti, fallback senza lezione; revisione/ripasso (US3) vengono gratis perché usano `expHTML`.
  3. Atlante: sezione Lezione, raccolta Confronti, copertura (US2, US4).
  3b. Glossario (US5): vista, navigazione con ritorno, ricerca/filtri, Sintesi, FAQ, collegamenti dai testi, export Markdown, stampa; `validate.py` per `glossary`/`faq`.
  4. Service worker, `lesson_test.py`, `glossary_test.py`, `pwa_test.py`, tutti i test.
  5. Contenuto blocco 1: 22 lezioni → confronti → ≥ 40 schede servizio + ≥ 20 FAQ → ≥ 110 mini-lezioni (≥ 5 per argomento), con verifica sulle fonti e `check_refs.py`. Le schede vengono prima delle mini-lezioni perché le mini-lezioni le collegano.
  6. Documenti (SPEC, QUESTION-GUIDE, CLAUDE.md, `docs/specs/023-…`), commit sul branch, domanda di merge.
  7. Blocchi successivi (~100 mini-lezioni e ~30 schede ciascuno) fino a 626/626 e a tutti i servizi in scope citati, in branch separati.

## Complexity Tracking

Nessuna violazione da giustificare.
