# Spec 021 — Flashcard requisito → servizio

| Voce | Valore |
|---|---|
| Stato | Completata — 128 carte (branch `feature/flashcards`) |
| Data | 2026-12-08 |
| Backlog | SPEC.md §6, Fase 2 |
| Dipende da | spec 017 (tabella keyword → answer), spec 008 (PWA), spec 009 (esporta/importa) |

## 1. Problema
Una domanda d'esame richiede 2 minuti e uno scenario lungo. Nei ritagli di tempo (metro, attese) serve un ripasso più rapido: riconoscere al volo il servizio giusto dalla parola chiave del requisito ("preserve the order" → SQS FIFO). La tabella keyword → answer della scheda Tips & tricks si può solo leggere.

## 2. Contenuto: `public/cards.json`
128 carte `{id, topic, front, back, refs}` in inglese, come le domande:
- `front`: il requisito o la parola chiave come appare negli scenari ("Unknown or changing access patterns");
- `back`: il servizio o la configurazione, con il dettaglio che decide (limiti, alternative sbagliate tipiche);
- `refs`: almeno un URL della documentazione AWS, verificato da `check_refs.py`.

Coprono tutti i 22 argomenti e includono le 21 righe della tabella keyword → answer (spec 017), che resta anche nella scheda Tips & tricks. Regola dei 3 mesi applicata: il timeout di Lambda resta 15 minuti, con la nota sui 30 minuti di novembre 2026.

`id` = `c-NNN`: come per le domande, non si cambia e non si riusa (è salvato in `saa_cards`). `validate.py` controlla campi, id unici, argomenti, fronti duplicati e `refs`, e stampa il prossimo id libero.

## 3. Comportamento
- **Home:** card "Flashcard" con filtro per argomento e conteggi (carte, nuove, da rivedere, sapute bene).
- **Giro di 20 carte:** prima quelle segnate "Da rivedere", poi le nuove, poi le sapute meno volte; ordine casuale dentro ogni gruppo, poi mescolate.
- **Carta:** domanda grande; un tocco (o Spazio/Invio) mostra la risposta, il link "Fonte" e i pulsanti "Da rivedere" / "Lo sapevo".
- **Fine del giro:** "Sapute X su 20", "Ripeti le N da rivedere" (solo quelle), "Altre 20 carte", "Torna alla home".
- **Ripasso (atlante):** ogni scheda argomento ha il pulsante "Flashcard · N".

## 4. Dati
- `saa_cards = {id: box}`: 0 = da rivedere, 1–3 = "Lo sapevo" consecutivi (massimo 3); assente = mai vista. "Da rivedere" riporta a 0.
- `saa_cards` è in `PDEF` (esporta, importa, gist). Un file senza `saa_cards` resta valido; valori fuori da 0–3 vengono rifiutati.
- `cards.json` è nella `SHELL` del service worker (`VERSION` → `saa-v3`), quindi funziona offline. Se il file manca, le flashcard restano disattivate e il resto dell'app funziona.

## 5. Criteri di accettazione
- [x] `validate.py` → OK; `check_refs.py` → OK (anche sulle carte).
- [x] Nuovo `tests/flashcard_test.py` (360 px, tema chiaro e scuro): conteggi in home; giro di 20 con le carte da rivedere incluse; risposta nascosta fino al tocco; pulsanti e link alti almeno 44 px; box salvati in `saa_cards`; schermata finale e ripetizione delle sole carte sbagliate; filtro per argomento dall'atlante; nessuno scroll orizzontale.
- [x] `pwa_test.py`: `cards.json` nella cache offline. `progress_test.py`: `saa_cards` esportato e importato, file senza `saa_cards` accettato, box non valido rifiutato.
- [x] Smoke, migration, exam, sync, study e ready test → OK.
