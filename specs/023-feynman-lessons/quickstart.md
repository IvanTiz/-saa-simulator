# Quickstart — verificare la spec 023

Su Windows usa `.venv/Scripts/python` al posto di `python3` per i test Playwright.

## 1. Dati

```bash
python3 tools/validate.py        # OK, zero WARN; stampa "lessons: N/626" e la copertura per argomento
python3 tools/lesson_stamp.py    # senza argomenti: nessuna mini-lezione da rileggere
python3 tools/compare_bank.py main   # OK: la banca non è cambiata
python3 tools/check_refs.py      # OK, inclusi i refs di learn.json (serve la rete)
```

Atteso al blocco 1: 22/22 lezioni di argomento, ≥ 110 mini-lezioni, ≥ 5 per argomento (SC-001); `glossary: ≥ 40 schede · copertura risposte ≥ 80%`, `faq: ≥ 20` (SC-011).

Prova negativa (poi annulla la modifica): cambia una parola nel testo di una domanda con mini-lezione → `validate.py` dà ERROR "mini-lezione da rileggere"; togli una riga da `no` → ERROR.

## 2. Test automatici (server avviato)

```bash
python3 -m http.server 8791 --directory public
python3 tests/lesson_test.py     # nuovo
python3 tests/glossary_test.py   # nuovo
python3 tests/smoke_test.py && python3 tests/migration_test.py && python3 tests/pwa_test.py \
 && python3 tests/progress_test.py && python3 tests/exam_test.py && python3 tests/sync_test.py \
 && python3 tests/study_test.py && python3 tests/ready_test.py && python3 tests/flashcard_test.py \
 && python3 tests/timing_test.py
```

`lesson_test.py` (360 px, chiaro e scuro) deve verificare:
- Pratica su un argomento con mini-lezioni: dopo "Verifica" le 7 sezioni nell'ordine del [contratto UI](contracts/ui.md); righe "Perché non le altre" = opzioni sbagliate, con la lettera corretta dopo il mescolamento; una "Choose two" con 3 righe.
- Domanda senza mini-lezione: spiegazione attuale, nessuna sezione vuota.
- Pannello: "Argomento", "Confronta", "Flashcard" si aprono con un tocco e si chiudono con un tocco; la domanda, la selezione e `S.cur` restano uguali; nessun cambio di `saa_cards`.
- Esame/Sprint: nessuna sezione della lezione prima della consegna; mini-lezione nella revisione dopo la consegna.
- Ripassa errori: mini-lezione dopo "Verifica".
- Atlante: sezione "Lezione" in 22 schede, voce "Confronti" con tutte le tabelle; tabelle senza scroll orizzontale della pagina.
- `learn.json` bloccato (route che risponde 404): l'app funziona come prima, nessun errore in console.
- Target ≥ 44 px per tutti i pulsanti nuovi; `scrollWidth ≤ 360`.

`glossary_test.py` (360 px, chiaro e scuro) deve verificare:
- Scheda "Glossario" visibile da home e atlante; pulsante "Glossario" in Pratica e Ripassa errori; assente durante Esame e Sprint non consegnati, presente nella revisione.
- Da una domanda di pratica verificata: apri il glossario, torna → stessa domanda, stessa selezione, mini-lezione ancora visibile.
- Ogni scheda aperta ha le sezioni nell'ordine del [contratto UI](contracts/ui.md) §4; correlazione toccata → si apre la scheda di destinazione.
- Ricerca "flow logs" → Amazon VPC con la funzionalità evidenziata; filtri categoria/argomento riducono il contatore.
- Sintesi: un blocco per categoria, frecce allineate; FAQ con collegamenti funzionanti.
- Esporta Markdown: il download (evento `download` di Playwright) contiene `## 🎯 Sintesi da memorizzare`, blocchi ```` ```text ````, almeno un albero `└──`, la sezione FAQ, nessun dato di `localStorage`; struttura conforme a [contracts/export-md.md](contracts/export-md.md).
- Stampa: con `page.emulate_media(media="print")` barre e pulsanti nascosti, tutte le schede aperte.
- Offline (contesto Playwright `offline`): glossario ed export funzionano dopo il primo caricamento.
- Target ≥ 44 px, `scrollWidth ≤ 360`.

`pwa_test.py`: `learn.json` nella cache offline, `VERSION` = `saa-v4`.

## 3. Prova a mano (dal telefono, come l'utente)

1. Pratica mirata su "Monitoring" → rispondi sbagliato a una domanda con mini-lezione: leggi la lezione in circa un minuto, apri "Confronta", chiudi, premi "Avanti".
2. Esame completo di 65 domande con timer e consegna: nessuna lezione durante l'esame; nella revisione le domande sbagliate hanno la mini-lezione.
3. Ripasso di un argomento dall'atlante: leggi la Lezione, apri un confronto, avvia "Pratica su questo argomento".
4. Modalità aereo: ricarica l'app installata, apri una mini-lezione e un confronto.
5. Glossario dal telefono: cerca "EFS", leggi cosa ha / non ha, apri "spesso confuso con", esporta il Markdown e aprilo in un'app di note; prova "Stampa / PDF" su A4 (SC-012).
6. Dopo il blocco 1: verifica qualitativa SC-008 con l'utente su 10 domande mai viste.
