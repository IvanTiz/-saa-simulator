# Quickstart — verificare la spec 025

```bash
python3 tools/validate.py          # OK, zero WARN (origin, patterns, nuove carte, schemi con "how")
python3 tools/lesson_stamp.py      # 0 da rileggere
python3 tools/compare_bank.py main # OK (solo domande nuove q-09xx)
python3 tools/check_refs.py        # OK (rete)
node tests/labs_unit.mjs           # tutti i casi di tests/lab_cases.json passano
```

Atteso: ~30 domande `q-09xx` con `origin` e mini-lezione; ~30 carte nuove; 22/22 argomenti con schema; ≥ 40 pattern; `CREDITS.md` e `public/credits.txt` con MIT e commit `85e7e15`; report `specs/025-mit-repo-import/report.md` che rende conto di tutti gli elementi esaminati.

## Test Playwright (server avviato)

```bash
python3 tests/plan_test.py   # nuovo: percorso, piano, checklist, obiettivo 85%
python3 tests/labs_test.py   # nuovo: laboratori nell'atlante e nel pannello
# + tutti i test esistenti
```

`plan_test.py` (360 px, chiaro e scuro), con `saa_date` seminata a oggi + 60, 14, 5, 1, 0 giorni:
- riga del percorso attesa (completo, fast, ultra-fast, ripasso leggero, giorno dell'esame);
- piano con Mattina/Pomeriggio/Sera (tranne `light`/`day`: niente argomenti nuovi); ogni pulsante apre la modalità indicata;
- checklist del periodo giusto (nessuna a 60 giorni); spunta salvata in `saa_check`, conservata dopo ricarica, presente in esporta/importa;
- obiettivo 85% con `saa_hist` seminato: ultime 3 simulazioni al 90%, 80%, 80% → media 83% → non raggiunto; 90%, 88%, 86% → media 88% → raggiunto; meno di 3 simulazioni → "x/3", non raggiunto;
- target ≥ 44 px, nessuno scroll orizzontale.

`labs_test.py`:
- voce "Laboratori" e 9 schede nell'atlante; ogni laboratorio si apre, calcola il caso di esempio con il risultato atteso, mostra fonti e provenienza; non raggiungibile durante uno Sprint;
- target ≥ 44 px, `scrollWidth ≤ 360`.

`progress_test.py`: `saa_check` esportata/importata; file senza `saa_check` accettato; valore non valido rifiutato.
`lesson_test.py` / `glossary_test.py`: sotto-scheda "Pattern" e sezione export; schemi nuovi nell'atlante.

## Prova a mano
Dal telefono: home con la data reale dell'esame → seguire il piano di oggi; un laboratorio IAM e uno CIDR; glossario → Pattern; una domanda nuova con la riga di provenienza; "Crediti e licenze".
