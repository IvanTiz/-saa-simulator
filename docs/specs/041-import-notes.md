# 041 — "Importa i miei appunti" (24/12/2026)

## Perché
L'utente ha già uno schema mentale in un file `.txt` e vuole portarlo in "La mia mappa".

## Comportamento
- In "La mia mappa": "Importa i miei appunti" (PC e telefono). Il file è solo letto e resta nel browser; UTF-8, massimo 1 MB.
- `splitNotes()` in `schema.js` divide il testo sulle righe vuote, salta la sezione del simulatore e usa una riga sola senza `→`, o con `->`, come titolo dei blocchi seguenti (di un solo elenco; gli altri prendono il nome dalle prime voci).
- `guessNotes()` in `app.js` propone argomento e ramo dal servizio più citato (titolo e intestazione pesano di più).
- Per ogni blocco Sì, No o Modifica; "Inserisci tutti" e "Scarta tutti" chiedono conferma. Dieci blocchi alla volta.
- L'id della voce è un'impronta del testo: rileggendo il file si propongono solo i blocchi nuovi. Un blocco cambiato nel file conta come nuovo.
- Gli scartati stanno in `saa_impno` (solo su questo dispositivo) e si possono riproporre.
- Le voci importate hanno `i: 1` in `saa_note`; nella mappa scritta sul file compare solo il titolo, perché il testo è già lì.
- Il pulsante "Collega il mio file .txt" si vede sempre dove il browser lo permette, anche con la mappa vuota.

## Verifica
`tests/flow_test.py`, più l'intera suite.
