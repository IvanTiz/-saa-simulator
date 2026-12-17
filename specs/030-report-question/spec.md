# Feature Specification: Segnala domanda

**Feature Branch**: `feature/report-question`

**Created**: 2026-12-17

**Status**: Done

**Input**: idea della roadmap del 08/12/2026: un link "Segnala domanda" che apre una issue GitHub con l'id della domanda, per annotare un errore mentre si studia dal telefono.

## User Story

Mentre fa pratica o rivede un esame, l'utente trova una domanda che gli sembra sbagliata (un fatto, un'opzione ambigua, un link rotto). Sotto la spiegazione tocca **⚑ Segnala un errore in questa domanda**: si apre in una nuova scheda la pagina "New issue" del repository, con titolo `[q-NNNN] Segnalazione domanda`, etichetta `bug` e un testo già compilato. Scrive cosa non va e invia. La correzione si fa poi in una sessione di lavoro sul repository.

## Requisiti

- **FR-001** Il link compare solo dopo la correzione, ovunque c'è la spiegazione (pratica, ripasso, revisione dell'esame), con o senza mini-lezione.
- **FR-002** Il testo contiene solo dati pubblici della domanda: id, dominio, argomento, task, inizio del testo (max 160 caratteri), testo della risposta giusta, e una traccia da completare. Mai dati di `localStorage` (token del gist, data d'esame, statistiche).
- **FR-003** Nuova scheda con `rel="noopener"`; area di tocco ≥ 44 px; nessuno scroll orizzontale a 360 px; temi chiaro e scuro.
- **FR-004** Nessuna chiave nuova in `localStorage`, nessun file nuovo per il service worker.

## Criteri di successo

- `tests/report_test.py` OK (link assente prima della verifica, URL, titolo, testo senza dati personali, 44 px, 360 px, due temi); tutta la suite OK.
