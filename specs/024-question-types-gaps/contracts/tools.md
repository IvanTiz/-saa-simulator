# Contratto degli strumenti — Spec 024

## `tools/classify.py`
- `python3 tools/classify.py --propose` → per ogni domanda senza `kind`/`qual` propone i valori con le regole di research R5 e li scrive; stampa i casi dubbi (più regole possibili) da rivedere a mano. Senza argomenti: stampa la distribuzione attuale.
- Non tocca `updated`, id, risposte, testo.

## `tools/td_report.py` (solo locale)
- `python3 tools/td_report.py "exam prep 11/exam prep 11"` → estrae il testo dei PDF in una cartella temporanea fuori dal repository, stampa le distribuzioni di research R1 (formati, domini, tipi, qualificatori, lunghezze) e la tabella delle lacune per servizio (R2). Output: solo numeri e nomi di servizi/concetti. Il report `specs/024-question-types-gaps/report.md` riporta questi numeri.
- Se la cartella non esiste: esce con un messaggio, codice 0.

## `tools/originality.py` (solo locale)
- Testi di confronto: set TD **e** Official Study Guide (se presenti in locale).
- `python3 tools/originality.py "exam prep 11/exam prep 11" [q-0627 …]` → per le domande indicate (default: tutte quelle da `q-0627`) controlla sequenze comuni di 10 parole (max 2) e Jaccard sui trigrammi (≥ 0,25) contro i set; stampa `id · max Jaccard · sequenze comuni` e mai il testo dei set; codice 1 se una domanda non passa.
- Se la cartella non esiste: "set non disponibili", codice 0 (non blocca chi non ha i PDF).

I PDF e i testi estratti non entrano mai nel repository (`exam prep 11/` resta non versionata).
