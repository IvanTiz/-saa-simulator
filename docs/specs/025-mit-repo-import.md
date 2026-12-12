# Spec 025 — Integrazione del repository open SAA-C03 (MIT)

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/mit-repo-import`) |
| Data | 2026-12-12 |
| Backlog | SPEC.md §6, Fase 2 |
| Documenti spec-kit | `specs/025-mit-repo-import/` (spec, piano, ricerca, data model, contratti, task, report) |

## 1. Problema
Il repository open `ChathurangaVKD/AWS-Certified-Solutions-Architect-Associate-SAA-C03` (licenza MIT, commit `85e7e15`) contiene domande, diagrammi, un master sheet di pattern, playbook interattivi e un piano di studio. L'utente voleva integrare quello che ha valore aggiunto, senza duplicare la banca e verificando ogni fatto.

## 2. Cosa cambia
- **Crediti**: `CREDITS.md` e `public/credits.txt` con il testo MIT, il link e il commit; link "Crediti e licenze" in home; riga di provenienza sotto le fonti degli elementi derivati (`origin: "mit-saa-c03"`).
- **Metodo di studio** nel pannello "Pronto all'esame?": percorso dai giorni rimasti, piano del giorno in mattina/pomeriggio/sera con pulsanti verso le modalità, checklist pre-esame salvata in `saa_check` (in `PDEF`, esportata e sincronizzata), obiettivo 85% nelle ultime 3 simulazioni.
- **Domande**: 19 nuove (`q-0901`–`q-0918`, `q-0924`) sui concetti che la banca non copriva, con mini-lezione; 5 scritte e poi tolte come doppioni (`q-0919`–`q-0923`, id bruciati); concetti verificati sulla exam guide (in scope, RETIRED).
- **Laboratori**: 9 calcolatori in `public/labs.js` come funzioni pure, nell'atlante, nelle schede degli argomenti e nel piano del giorno; 41 casi di prova in `tests/lab_cases.json` con fonte AWS (`node tests/labs_unit.mjs`).
- **Schemi**: 22/22 argomenti con schema (nuovi `files`, `mon`, `iac`, `cont`, `cost`, secondo schema `ebs`), con "Come leggere lo schema".
- **Pattern d'esame**: 49 pattern requisito → architettura nella sotto-scheda "Pattern" del glossario e nell'export Markdown.
- **Flashcard**: le carte previste non sono state scritte; su richiesta dell'utente l'intera funzione Flashcard è stata tolta dall'app (service worker `saa-v7`; i file di progressi con `saa_cards` si importano ancora).

## 3. Criteri di accettazione
- [x] `validate.py` OK senza WARN; `compare_bank.py main` OK; `lesson_stamp.py` 0 da rileggere; `check_refs.py` OK (anche le fonti dei laboratori); `originality.py` 0 casi sulle domande nuove.
- [x] `node tests/labs_unit.mjs`, `tests/labs_test.py`, `tests/plan_test.py` e tutti i test Playwright esistenti → OK.
- [x] Report con il 100% degli elementi esaminati (`specs/025-mit-repo-import/report.md`).
