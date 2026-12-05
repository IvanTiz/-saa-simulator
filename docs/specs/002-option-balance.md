# Spec 002 — Opzioni di lunghezza equilibrata

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/option-balance`) |
| Data | 2026-12-05 |
| Backlog | SPEC.md §6, Fase 1, punto 1 |
| Problema collegato | SPEC.md §5.1 |
| Dipende da | spec 001 (ID stabili: si possono modificare le domande senza toccare i progressi) |
| Sblocca | crescita della banca verso 350–400 domande con una regola di qualità già misurata |

## 1. Problema
All'esame vero le opzioni hanno lunghezza e tono simili. Nella nostra banca no: la risposta giusta si riconosce spesso perché è la più lunga e la più precisa. Chi studia impara a scegliere l'opzione più lunga invece del servizio giusto, e il punteggio del simulatore risulta più alto di quello reale.

Misure sulla banca attuale (260 domande, 246 a risposta singola, 14 "Choose two"):

| Misura | Valore | Atteso a caso |
|---|---|---|
| Domande in cui la giusta è l'opzione più lunga | 169 (65%) | circa 25% |
| WARN attuali (giusta > 1,6 × la seconda più lunga, solo risposta singola) | 75 | 0 |
| Giusta > 1,2 × l'opzione più lunga tra le altre (risposta singola) | 123 | — |
| "Choose two" con le due giuste che sono le due più lunghe | 9 su 14 | circa 1 su 10 |

Il WARN di oggi vede solo i casi estremi (soglia 1,6) e ignora le "Choose two". Esempio tipico, `q-0241`: "DynamoDB Standard-Infrequent Access table class" contro "DAX", "Global tables", "Strongly consistent reads".

La **posizione** della risposta non è un problema: nei dati la giusta è spesso la B, ma l'app mescola le opzioni a ogni sessione (`shuf` in `index.html`).

## 2. Obiettivi
1. Nessuna domanda in cui la lunghezza tradisce la risposta (soglie in §4.1).
2. A livello di banca, la giusta è l'opzione più lunga in una quota **tra il 15% e il 30%** delle domande (a caso sarebbe circa il 25%).
3. `validate.py` misura entrambe le cose, anche per le "Choose two", e lo fa per ogni domanda nuova.
4. Ogni domanda riscritta ha i `refs` alla documentazione AWS usata per verificarla.

## 3. Non obiettivi
- Non si cambia **cosa** chiede la domanda né quale servizio è la risposta giusta: indici in `answers` invariati, stesso concetto d'esame.
- Non si aggiungono domande nuove (spec separata, Fase 1 punto 4).
- Non si compilano i `refs` delle domande non toccate (resta la voce di backlog, per le restanti).
- Nessuna modifica a `index.html` né ai dati utente: gli `id` restano uguali, quindi `saa_wrong` continua a funzionare.

## 4. Soluzione

### 4.1 Regole di lunghezza (in `validate.py`)
Lunghezza = numero di caratteri dell'opzione.

| Regola | Livello | Condizione |
|---|---|---|
| R1 — risposta singola | WARN | la giusta è la più lunga **e** supera di oltre 1,2 volte la più lunga delle altre |
| R2 — "Choose two" | WARN | le due giuste sono le due più lunghe **e** la più corta delle due supera di oltre 1,2 volte la più lunga delle sbagliate |
| R3 — banca | WARN | la giusta (o una delle giuste) è la più lunga in più del 30% o in meno del 15% delle domande (sotto il 15% l'indizio si rovescia: "scegli la più corta") |
| R4 — opzione troppo corta | WARN | un distrattore è lungo meno di un terzo della giusta (es. "DAX" contro una frase di 45 caratteri) |

`validate.py` stampa anche un riepilogo: domande che violano R1/R2/R4 e percentuale di R3. Le soglie stanno in costanti all'inizio dello script.

Restano WARN e non errori: possono esistere casi legittimi (un nome di servizio lungo per natura). Una domanda che resta in WARN dopo la revisione va motivata in una lista di eccezioni in `validate.py` (`LENGTH_OK = {"q-0xxx": "motivo"}`), che silenzia R1/R2/R4 per quell'id.

### 4.2 Come si riscrive una domanda
Per ogni domanda segnalata, nell'ordine:
1. **Accorciare la giusta**: togliere dettagli che servono solo a renderla "completa" (vanno nella spiegazione), usare il nome breve ufficiale se esiste ("S3 Standard-IA" invece della frase).
2. **Allungare i distrattori** con lo stesso livello di dettaglio della giusta: ogni distrattore diventa una soluzione plausibile e specifica (servizio + come lo si userebbe), ma sbagliata per un motivo preciso.
3. **Verificare** sulla documentazione AWS che la giusta resti giusta e che ogni distrattore sia davvero sbagliato per il motivo indicato. Regola dei 3 mesi e divieto di servizi dismessi come risposta, come da `CLAUDE.md`.
4. **Spiegazione**: se necessario, dire perché i distrattori principali sono sbagliati (aiuta lo studio, non cambia la risposta).
5. Aggiungere `refs` (gli URL usati al punto 3) e aggiornare `updated` alla data della modifica.

Esempio (`q-0241`), a titolo indicativo:
- giusta: "Switch the table to the DynamoDB Standard-IA table class"
- distrattori: "Add a DAX cluster in front of the table to cache reads", "Convert the table to a global table in a cheaper Region", "Switch reads to strongly consistent reads to reduce RCUs"

### 4.3 Ordine di lavoro
Per argomento, partendo dai più colpiti (msg 15, s3 12, edge 9, db 9, conn 7, elb 7, ddb 7, ec2 7, …), un commit per argomento. Così ogni commit è rivedibile in pochi minuti e un errore di contenuto resta circoscritto.

Dentro ogni argomento si sistemano prima le violazioni di R1/R2/R4, poi, se R3 è ancora sopra il 30%, le domande in cui la giusta è la più lunga anche se di poco.

### 4.4 Script di controllo delle modifiche
Nuovo `tools/compare_bank.py <ref-git>` (es. `main`): confronta `bank.json` con la versione al commit indicato e segnala come errore, per ogni `id`:
- `id` sparito o aggiunto;
- `domain`, `topic` o `answers` cambiati;
- numero di opzioni cambiato.

Stampa l'elenco delle domande modificate senza `refs` o con `updated` non aggiornato. Serve a garantire l'obiettivo "nessun cambio di significato strutturale" in modo automatico; il cambio di significato del testo resta da rivedere a mano.

### 4.5 Documentazione
- `docs/QUESTION-GUIDE.md`: le regole R1–R4 con l'esempio di §4.2.
- `docs/SPEC.md` §5.1: risolto (o numero residuo di eccezioni); §6: spuntare la voce.
- `CLAUDE.md`, "Prima di consegnare una modifica": aggiungere `compare_bank.py` quando si modificano domande esistenti.

## 5. Test
- `validate.py` → OK; zero WARN di R1, R2, R4 tranne le eccezioni motivate; R3 tra 15% e 30%.
- `compare_bank.py main` → nessun errore.
- `smoke_test.py` e `migration_test.py` → OK (nessuna modifica attesa all'app, ma il contenuto cambia).
- Controllo a campione: 10 domande riscritte, scelte a caso, rilette a mano contro le fonti in `refs`.

## 6. Criteri di accettazione
- [x] `validate.py` implementa R1–R4 e il riepilogo; le soglie sono costanti.
- [x] Zero WARN di lunghezza, salvo le eccezioni in `LENGTH_OK`, ciascuna con un motivo. (Nessuna eccezione è servita.)
- [x] La giusta è l'opzione più lunga nel 15–30% delle domande: 54 su 260 (21%).
- [x] `compare_bank.py main` → nessun errore: stessi 260 `id`, `answers`, `domain` e `topic`.
- [x] Ogni domanda modificata ha `refs` (solo URL docs.aws.amazon.com / aws.amazon.com) e `updated` aggiornato: 154 domande, 162 URL distinti, tutti verificati.
- [x] Nessun servizio dismesso introdotto come risposta giusta; regola dei 3 mesi rispettata.
- [x] Smoke test e migration test → OK.
- [x] Documentazione aggiornata (§4.5).

## 7. Rischi
| Rischio | Mitigazione |
|---|---|
| Riscrivendo si cambia il significato o si rende giusto un distrattore | Verifica sulla doc AWS per ogni opzione toccata; `refs` obbligatori; `compare_bank.py`; revisione a campione |
| Distrattori allungati diventano assurdi o ovviamente sbagliati (nuovo indizio) | Regola di §4.2 punto 2: ogni distrattore è una soluzione reale usata nel posto sbagliato |
| Si sposta l'indizio dalla lunghezza al tono (la giusta è l'unica "precisa") | Stesso livello di dettaglio per tutte le opzioni; controllo a campione |
| Errori nell'esame vero causati da un fatto sbagliato introdotto ora | Mai un fatto senza fonte ufficiale; nel dubbio la domanda va in `LENGTH_OK` invece di essere riscritta |
| Lavoro lungo (circa 130–180 domande) | Un commit per argomento; la spec si può chiudere per fasi (R1/R2/R4 prima, R3 dopo) |

## 8. Piano di lavoro
1. `validate.py`: regole R1–R4, riepilogo, `LENGTH_OK`. Misura di partenza.
2. `tools/compare_bank.py`.
3. Riscrittura per argomento, un commit ciascuno, con `validate.py` e `compare_bank.py main` dopo ogni commit.
4. Se R3 > 30%: secondo giro sulle domande con la giusta di poco più lunga.
5. Smoke test, migration test, controllo a campione.
6. Documentazione (§4.5).

## 9. Decisioni
- Soglie: **1,2** per R1/R2, **30%** per R3, un terzo per R4 (più severe della proposta iniziale 1,3 / 35%, per avvicinarsi all'esame vero). Deciso il 2026-12-05.
- Soglia minima del 15% per R3, aggiunta dopo il primo argomento: riscrivendo msg la giusta non era più mai la più lunga, indizio rovesciato. Si punta a circa il 25% anche dentro ogni argomento. Deciso il 2026-12-05.
- `refs` obbligatori per le domande riscritte. Deciso il 2026-12-05.
- Revisione: mi fermo dopo i primi due argomenti (msg, s3) per una revisione dello stile, poi si prosegue e si rivede il riepilogo a fine lavoro. Deciso il 2026-12-05.

## 10. Note di implementazione
- Risultato: da 131 domande con problemi di lunghezza a 0; giusta più lunga dal 66% al 21%. 154 domande riscritte, in un commit per argomento o piccolo gruppo di argomenti.
- Nessuna risposta è cambiata. Alcune spiegazioni sono state completate con il motivo per cui i distrattori sono sbagliati.
- Nuovo `tools/check_refs.py`, non previsto nella spec: docs.aws.amazon.com risponde HTTP 200 anche per le pagine inesistenti (pagina JavaScript che reindirizza alla home della guida). Tre URL sbagliati erano entrati nei primi commit e sono stati corretti. Lo script considera errore quella pagina di reindirizzamento.
- Aggiornamenti trovati durante la verifica sulla documentazione:
  - Well-Architected, Operational Excellence: i principi sono stati rivisti; "Perform operations as code" è diventato "Safely automate where possible" (spiegazione di `q-0249`).
  - RDS: la doc cita le Blue/Green Deployments come altro modo per cifrare un'istanza esistente; la risposta d'esame resta la copia cifrata dello snapshot, la novità è una nota nella spiegazione (`q-0118`).
  - DynamoDB TTL: la cancellazione avviene di solito entro pochi giorni dalla scadenza; aggiunto alla spiegazione di `q-0135`.
  - DAX non mette in cache le letture strongly consistent ma le inoltra a DynamoDB: corretta la spiegazione di `q-0134`, che diceva che DAX supporta solo letture eventually consistent.
- Le 106 domande non toccate non hanno ancora `refs`: resta la voce di backlog "Aggiungere `refs` per singola domanda".

