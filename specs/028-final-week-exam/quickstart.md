# Quickstart: verificare l'Esame finale (spec 028)

## Prerequisiti

```bash
python3 -m http.server 8791 --directory public     # http://localhost:8791
```
Su Windows: `.venv/Scripts/python` per i test Playwright.

## Scenari

1. **Composizione (SC-002, SC-001)** — `node tests/final_unit.mjs`: 100 composizioni con progressi casuali a seme → sempre 65 id distinti, 20/17/15/13 per dominio, ripasso ≤ 8/7/6/5; con ≥ 26 domande in ripasso ben distribuite, ≥ 23 di fonte "r"; progressi vuoti → tutte "u".
2. **Avvio e svolgimento (US1)** — in `tests/final_test.py`: progressi simulati (30 in ripasso, un argomento al 50% su 20 risposte), tocco su "Esame finale" → 65 domande, timer 130:00, nessuna fonte visibile.
3. **Ripresa (US1-4, FR-012)** — ricarica a metà → scheda "Esame finale in corso" → riprendi → stessa domanda, timer che ha continuato, fonti intatte in `saa_exam`.
4. **Un solo esame in corso (US1-5)** — con uno sprint in corso, "Esame finale" mostra il messaggio di ripresa.
5. **Risultato per fonte (US2)** — consegna → `#srcs` con le righe per fonte e somma 65; storico con "Finale"; lista di ripasso aggiornata con le regole della spec 018.
6. **Evidenza (US3)** — data fra 5 giorni → `#goFinal.pri` e voce `data-act="final"` nel piano; fra 20 giorni → nessuna delle due.
7. **Mobile** — 360 px, temi chiaro e scuro: nessuno scroll orizzontale, pulsanti ≥ 44 px.
8. **Piano e Domini (US4)** — `tests/plan_test.py` per ogni percorso: nessuna voce per argomento, una voce d'esame sempre (`final` da 0 a 7 giorni), scheda `#rdDom` con `dom:1…4`, tocco su un dominio → pratica; `tests/final_test.py`: Esame finale proposto anche il giorno prima, con tutto il dominio 4 visto al 90% solo il dominio 4 è spuntato.

## Prima di consegnare

```bash
python3 tools/validate.py                 # OK senza WARN (dati invariati)
node tests/final_unit.mjs
python3 tests/final_test.py
python3 tests/pwa_test.py                 # final.js in SHELL, VERSION saa-v9
# più tutta la suite di CLAUDE.md (smoke, migration, progress, exam, sync, study, study_expl,
# ready, plan, timing, lesson, glossary, types, tasks, labs, labs_unit)
```
Prova a mano dal telefono: un Esame finale completo con consegna.
