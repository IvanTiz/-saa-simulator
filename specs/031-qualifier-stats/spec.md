# Feature Specification: Statistiche per qualificatore

**Feature Branch**: `feature/qualifier-stats`

**Created**: 2026-12-18

**Status**: Done

**Input**: idea della roadmap del 08/12/2026: statistiche per qualificatore del requisito (MOST cost-effective, LEAST operational overhead…), per capire su quale tipo di richiesta si sbaglia di più nelle ultime due settimane prima dell'esame.

## User Story

L'utente apre la home e trova la sezione **Qualificatori**: una barra per ogni qualificatore su cui ha già risposto almeno 5 volte, dal più debole al più forte, con la percentuale di risposte giuste e quante domande di quel qualificatore ha visto sul totale della banca. Sotto ogni qualificatore sotto il 70% tocca **Pratica su questo qualificatore** e parte una pratica su tutte le domande di quel qualificatore, prima quelle mai viste. Nella card **Pratica mirata** il filtro **Qualificatore** si combina con dominio, argomento, tipo e task.

## Requisiti

- **FR-001** Le statistiche si calcolano da `saa_q` (risposte `n` e giuste `c` per domanda), come per i tipi (spec 024) e i task (spec 026): nessuna chiave nuova in `localStorage`, nessun cambio al file dei progressi.
- **FR-002** Sono esclusi i quesiti con `qual: "none"`. Un qualificatore compare solo con almeno 5 risposte (`QMIN`). L'ordine va dal più debole al più forte.
- **FR-003** Il pulsante di pratica compare sotto il 70%, la stessa soglia delle altre sezioni. Avvia la pratica su tutte le domande del qualificatore e azzera gli altri filtri.
- **FR-004** Filtro `pQual` in Pratica mirata, con le sole voci presenti nella banca. I collegamenti rapidi (argomento, tipo, task, dominio, qualificatore) passano da `pracWith()`, che imposta i filtri richiesti e azzera gli altri.
- **FR-005** Area di tocco ≥ 44 px, nessuno scroll orizzontale a 360 px, temi chiaro e scuro.

## Criteri di successo

- `tests/qual_test.py` OK (nessuna sezione senza dati; soglia di 5 risposte; ordine; percentuale e domande viste; pulsante solo sotto il 70%; filtri azzerati; filtro da solo e insieme al dominio; nessuna chiave nuova; 44 px; 360 px; due temi). Tutta la suite OK.
