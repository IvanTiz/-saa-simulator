# Spec 028 — Esame della settimana finale

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/final-week-exam`) |
| Data | 2026-12-16 |
| Documenti spec-kit | `specs/028-final-week-exam/` (spec, piano, research, data model, contratti, task) |
| Dipende da | spec 012 (modalità esame), 018 (ripasso spaziato), 020/025 (data e piano), 022 (Sprint), 024/026 (statistiche per argomento e task) |

## 1. Problema
Nei giorni finali l'esame completo sceglie solo per "meno viste" e il ripasso errori non ha tempo né pesi: manca una simulazione realistica fatta delle domande da cui l'utente impara di più.

## 2. Comportamento
- Pulsante **"Esame finale"** nella scheda dell'esame: 65 domande, 130 minuti, stesse regole dell'esame completo (nessun indizio, revisione, consegna, ripresa, niente lezioni prima della consegna).
- Per ogni dominio (20/17/15/13) le domande vengono da quattro fonti in ordine: **ripasso** (`saa_wrong`, prima la proporzione di giuste più bassa, fino al 40% del dominio: 8/7/6/5), **punti deboli** (argomenti o task con almeno 10 risposte e meno del 70%, prima le meno viste, fino al 30% più i posti lasciati dal ripasso), **mai viste**, **altre** (le meno viste). Una domanda conta una volta sola. Poi tutte mescolate: la fonte non si vede durante l'esame.
- **Risultato**: sezione "Da dove venivano le domande" con giuste/totale per fonte; "Tutte mai viste" per un utente nuovo.
- **Storico**: modalità "Finale", che conta come "Esame" nel pannello "Pronto all'esame?" (medie e ultimo esame del piano).
- **Settimana finale**: con la data d'esame fra 0 e 7 giorni (ultimi 2 compresi) il pulsante "Esame finale" è quello in evidenza e il piano del giorno propone "Esame finale (65 domande mirate)" al posto dell'esame completo.
- **Piano senza argomenti** (richiesta dell'utente, 16/12/2026): il piano del giorno propone sempre un esame e non propone più lezioni, pratica su argomento o task, laboratori.
- **Scheda Domini** nel pannello "Pronto all'esame?": i 4 domini si spuntano da soli con almeno l'80% delle domande viste e il 75% di risposte giuste (da `saa_q`); ogni riga mostra le due percentuali e avvia la pratica sul dominio.

## 3. Dati
- Nessuna chiave nuova; formato dei progressi esportati invariato.
- `saa_exam` (non esportato) accetta `k: "final"` e, per ogni domanda, `s` (fonte `r`, `w`, `u`, `o`).
- Composizione in `public/final.js` (`composeFinal`, funzione pura), aggiunto a `SHELL`; `VERSION` del service worker `saa-v9`.

## 4. Criteri di accettazione
- [x] `node tests/final_unit.mjs`: 100 composizioni su progressi casuali (65 distinte, quote per dominio, tetti del ripasso, fonti coerenti) e casi: progressi vuoti, ≥ 23 dal ripasso con 32 domande in ripasso ben distribuite, ordine per proporzione di giuste, argomento e task deboli, domanda in ripasso e debole contata una volta, stesso seme stesso risultato.
- [x] `tests/final_test.py` (tema chiaro e scuro): avvio, timer 130:00, nessuna fonte e nessun glossario durante l'esame, quote e fonti in `saa_exam`, ripresa dopo ricarica, un solo esame o sprint in corso, risultato per fonte, storico "Finale", lista di ripasso aggiornata (spec 018), export con le stesse chiavi, evidenza e voce del piano a 5 giorni e non a 20 o senza data, 360 px senza scroll orizzontale e pulsante ≥ 44 px.
- [x] `tests/plan_test.py` e `tests/tasks_test.py` aggiornati: nessun argomento nel piano, voce d'esame sempre presente, scheda Domini.
- [x] Tutta la suite di `CLAUDE.md` verde.
