# 040 — "La mia mappa": mappa concettuale degli argomenti deboli (24/12/2026)

## Perché
L'elenco di errori della spec 039 non serve al ripasso finale come lo vuole l'utente: una mappa concettuale con gli argomenti più deboli da ricordare, costruita dall'app e **solo con ciò che sceglie**.

## Come si alimenta
- Dopo un errore o un dubbio l'app chiede "Vuoi inserirlo nella tua mappa?": sotto la spiegazione e, se non si è risposto, una volta sola premendo "Avanti". Sì (con una frase facoltativa) inserisce; No scarta, ma resta "+ Aggiungi alla mia mappa".
- Durante esami e sprint non chiede nulla: gli errori vanno in "Da decidere", raggiungibile dal risultato e dalla mappa.
- A mano: "+ Nuova voce", oppure dalle schede del glossario e dai confronti.

## Dati
`saa_note = {id: {t, d, s, b?, p?}}`: `t` frase dell'utente (massimo 1500 caratteri), `d` giorno dell'ultimo errore, `s` 1 = nella mappa, 0 = da decidere, `b` ramo scelto dall'utente, `p` argomento (solo per le voci scritte a mano, id `u-…`). Le voci della spec 039 senza `s`: quelle con testo dell'utente sono nella mappa, le altre da decidere.

## Mappa
- Argomento → ramo (servizio della prima scheda `gl`, oppure `b`) → concetto (regola d'esame della mini-lezione) + frase. "Non confondere con" e "Collegato a" vengono dalle relazioni del glossario.
- Livello dell'argomento (`level()` in `schema.js`): debole = almeno 4 errori aperti, oppure errori aperti e meno del 60% di risposte giuste (da 3 risposte in su); da rinforzare = errori aperti o meno del 70%; altrimenti a posto. Prima i più deboli; quelli a posto sono chiusi.
- Ogni ramo ha il ripasso delle sue domande; se c'è una pratica in corso chiede conferma.
- "Ripassa a memoria": tutto chiuso, rami senza nome e risposte nascoste.
- File `.txt`: come nella spec 039, ma con la mappa in testo; una sezione scritta con i marcatori vecchi viene sostituita. Il passaggio è solo dall'app al file.

## Verifica
`tests/flow_test.py`, più l'intera suite. `tests/mapask.py` risponde No alla domanda nelle altre prove.
