# Spec 024 — Tipi di domanda e domande sulle lacune

| Voce | Valore |
|---|---|
| Stato | Completata — blocco 1 (branch `feature/question-types`) |
| Data | 2026-12-12 |
| Backlog | SPEC.md §6, Fase 1 |
| Documenti spec-kit | `specs/024-question-types-gaps/` (spec, piano, ricerca, data model, contratti, task, report) |

## 1. Problema
L'utente ha 8 set di pratica commerciali (Tutorials Dojo, 479 domande) e la Official Study Guide (1ª ed. 2017): voleva usarli per integrare il simulatore e rivedere i tipi di domanda. Sono protetti da copyright e il simulatore è pubblico: si usano solo per l'analisi.

## 2. Analisi (solo numeri, `specs/024-question-types-gaps/report.md`)
Classificati con le stesse regole, i set hanno più domande con qualificatore (20,5% vs 15,3%), di migrazione/ibrido (13,6% vs 8,6%) e a risposta multipla (14% vs 9%), più "highly available" e "LEAST operational overhead"; la banca non aveva "Choose three". Lacune per servizio: migrazione (DMS, DataSync, Storage Gateway, Transfer Family, Data Transfer Terminal, MGN), Auto Scaling e ALB, container, CloudWatch/EventBridge, Aurora, FSx, Network Firewall, analytics.

## 3. Cosa cambia
- **Dati**: `kind` e `qual` obbligatori in ogni domanda (regole in `tools/kinds.py`, classificazione rivista a mano); "Choose three" (3 risposte, 6 opzioni).
- **App**: filtro "Tipo di domanda" in Pratica mirata; tag tipo · qualificatore dopo la verifica e nella revisione (mai durante esame/Sprint); sezione "Tipi di domanda" in home dai progressi esistenti (nessuna chiave nuova), con "Pratica su questo tipo"; etichette "Choose two/three" e titolo della mini-lezione per 3 risposte.
- **Contenuti**: 79 domande originali q-0627–q-0705 con mini-lezione (25 migrazione, 12+ configurazione, 30+ risposte multiple, 5 Choose three); 11 domande esistenti con il qualificatore reso esplicito.
- **Strumenti**: `classify.py`, `pdftext.py`, `td_report.py` e `originality.py` (locali, nessun testo di terzi in output né nel repository); `.gitignore` per il materiale protetto.

## 4. Risultati
705 domande; qualificatore 17,0%, migrazione 11,2%, configurazione 8,5%, risposte multiple 12,3% (5 Choose three), LEAST operational overhead 5,0%, highly available 3,1% (obiettivo 4% non ancora raggiunto); domini 30,2/25,4/25,1/19,3%.

## 5. Criteri di accettazione
- [x] `validate.py` OK, 0 WARN; `compare_bank.py main` OK; `lesson_stamp.py` 0 da rileggere; `originality.py` 0 casi su tutte le 705 domande.
- [x] `tests/types_test.py` e tutti i test esistenti → OK.
- [ ] `check_refs.py` (rete) e prova a mano dal telefono.
