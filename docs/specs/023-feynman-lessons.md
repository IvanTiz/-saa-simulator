# Spec 023 — Lezioni Feynman, glossario e collegamenti dopo ogni risposta

| Voce | Valore |
|---|---|
| Stato | Completata — blocco 1 (branch `feature/feynman-lessons`) |
| Data | 2026-12-11 |
| Backlog | SPEC.md §6, Fase 2 |
| Documenti spec-kit | `specs/023-feynman-lessons/` (spec, piano, ricerca, data model, contratti, quickstart, task, scelte del blocco 1) |
| Dipende da | spec 004 (fonti), 012 (modalità esame), 018 (ripasso), 021 (flashcard), 008 (PWA) |

## 1. Problema
Dopo la risposta l'app mostrava una spiegazione in prosa di 2–4 frasi: si imparava la risposta a quella domanda, non il **metodo** per arrivarci. L'utente ha chiesto, sul modello di una lezione d'esempio (VPC Flow Logs) e dei suoi appunti, una spiegazione col metodo Feynman, collegamenti e un glossario sempre disponibile che riunisca i ragionamenti in un unico schema.

## 2. Decisioni con l'utente
Lingua ibrida (spiegazioni in italiano, keyword e regole in inglese, nessuna traduzione della domanda); lezioni per argomento + mini-lezione per domanda; Feynman come stile della spiegazione (nessuna interazione in più); collegamenti ad argomento e schema, confronti, flashcard; appunti dell'utente solo come stile; contenuti a blocchi, prima i più utili; glossario sempre disponibile tranne durante esame e Sprint in corso, esportabile in Markdown e stampa/PDF.

## 3. Contenuto: `public/learn.json` (blocco 1)
- **22 lezioni per argomento**: idea, paragone, come leggere lo schema, regole d'esame (EN), trappole, da memorizzare.
- **18 confronti** `k-NNN` tra servizi confondibili (logging, messaggistica, storage, DR, endpoint, firewall, cache, compute, chiavi, database, connettività, traffico globale, load balancer, sicurezza, migrazione, analytics, identità, opzioni d'acquisto).
- **122 mini-lezioni** (5 per argomento, 7 per msg, s3, sec, iam, edge, db), scelte con la regola di `specs/023-feynman-lessons/block1.md`; 80 collegate a flashcard.
- **78 schede del glossario** con lo stesso schema; coprono il 97% delle domande la cui risposta giusta nomina un servizio (78% di tutte le domande: le altre risposte sono concetti, impostazioni o pilastri).
- **23 FAQ** di ragionamento.

## 4. Comportamento
- **Mini-lezione** dopo "Verifica" (pratica, ripassa errori) e nella revisione di esame e Sprint dopo la consegna; senza mini-lezione resta la spiegazione di sempre. Le righe dei distrattori usano la lettera mostrata in quella sessione e segnano la risposta data.
- **Pannello dei collegamenti** sopra la domanda (argomento con schema e lezione, confronto, scheda del glossario, flashcard in sola lettura): si apre e si chiude con un tocco, la sessione non cambia, `saa_cards` non cambia.
- **Glossario**: terza scheda in alto e pulsante "Glossario" in pratica e ripassa errori, con ritorno alla stessa domanda; nascosto durante esame e Sprint in corso. Schede, Sintesi da memorizzare, FAQ, ricerca (anche per funzionalità e alias), filtri per categoria e argomento, esportazione Markdown (`saa-glossario-AAAA-MM-GG.md`, senza dati personali) e stampa/PDF.
- **Atlante**: lezione in ogni scheda, riga "Mini-lezioni: N su M domande", voce "Confronti".
- In pratica la barra con "Avanti" resta fissa in basso, così si raggiunge anche con una lezione lunga.
- `learn.json` è opzionale e non rallenta l'avvio; `learn.js` e `learn.json` sono nella cache offline (`saa-v4`).

## 5. Dati e strumenti
- Nessuna nuova chiave di `localStorage`; esporta/importa e gist invariati.
- `tools/learn_check.py` (da `validate.py`): struttura, keyword presenti nella domanda, una riga per ogni opzione sbagliata, collegamenti esistenti, lunghezze, servizi dismessi, impronta della domanda, copertura; le domande da `q-0627` devono avere la mini-lezione.
- `tools/lesson_stamp.py`: mini-lezioni da rileggere dopo una modifica della domanda.
- `tools/check_refs.py` controlla anche i `refs` di `learn.json`.

## 6. Criteri di accettazione
- [x] `validate.py` → OK, zero WARN; `lesson_stamp.py` → 0 da rileggere; `compare_bank.py main` → OK.
- [x] Nuovi `tests/lesson_test.py` e `tests/glossary_test.py` (360 px, chiaro e scuro) → OK; `pwa_test.py` controlla `learn.js`, `learn.json` e `saa-v4`.
- [x] Smoke, migration, pwa, progress, exam, sync, study, ready, flashcard e timing test → OK.
- [ ] Prova a mano dal telefono (esame completo, ripasso di un argomento, glossario, export e stampa) e verifica qualitativa SC-008 con l'utente.

## 7. Prossimi blocchi
Circa 100 mini-lezioni e 30 schede per blocco fino a 626/626, scegliendo dalla riga `lessons by topic` e da `most cited without a card` di `validate.py`.
