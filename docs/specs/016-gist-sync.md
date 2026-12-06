# Spec 016 — Sincronizzare i progressi con un gist GitHub

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/gist-sync`) |
| Data | 2026-12-06 |
| Backlog | SPEC.md §6, Fase 3 |
| Dipende da | spec 009 (esporta/importa progressi), spec 008 (PWA) |

## 1. Problema
I progressi (errori, statistiche, storico) stanno in `localStorage` di un solo browser. Per passarli da telefono a PC oggi bisogna esportare un file e importarlo (spec 009).

La Fase 3 del backlog prevedeva API Gateway + Lambda + DynamoDB con Cognito, ma l'utente **non ha un account AWS** e ha chiesto di usare gli strumenti che ha già: GitHub (repository e GitHub Pages).

## 2. Scelta
I progressi vanno in un **gist segreto** dell'account GitHub dell'utente, letto e scritto dal browser con l'API REST di GitHub. Nessun server, nessun costo, nessuna build.

- **Autenticazione:** un token *fine-grained* creato dall'utente con il solo permesso account **Gists: Read and write** (l'endpoint "Create a gist" richiede "Gists" user permissions (write); la lista dei gist dell'utente non richiede permessi). Il token si incolla una volta per dispositivo.
- **CORS:** l'API REST di GitHub accetta richieste cross-origin da qualsiasi origine (`Access-Control-Allow-Origin: *`, con `Authorization` e `Content-Type` ammessi), quindi funziona da GitHub Pages.
- **Contenuto del gist:** un file `saa-progress.json` con lo stesso JSON del file esportato (spec 009: `app`, `format: 1`, `exported`, `data`), validato con lo stesso `parseProg()`.
- **Statistiche di team: escluse.** Senza un server non c'è un posto sicuro dove aggregare i dati di più persone; si possono riprendere se un giorno ci sarà un backend.

## 3. Comportamento
Riquadro "Sincronizza con GitHub" nella sezione "I tuoi progressi":

| Azione | Cosa fa |
|---|---|
| Collega | Con il token, cerca un gist con descrizione `SAA-C03 simulator progress (saa-c03-simulator)` e il file `saa-progress.json`. Se c'è, lo collega **senza sovrascriverlo** e suggerisce "Scarica". Se non c'è, crea un gist segreto con i progressi di questo browser. |
| Carica su GitHub | Sostituisce il contenuto del gist con i progressi di questo browser. Se il gist è stato aggiornato da un altro dispositivo dopo l'ultima sincronizzazione di questo browser (`updated_at` diverso), chiede conferma prima. Se il gist è stato cancellato, ne crea uno nuovo. |
| Scarica da GitHub | Mostra la stessa conferma dell'importazione da file (errori, tentativi, data) e, se confermato, **sostituisce** i progressi di questo browser. Come nella spec 009: sostituzione, mai unione. |
| Scollega | Toglie il token da questo browser. Il gist resta nell'account. |

- La sincronizzazione è **manuale**: un caricamento automatico a fine esame potrebbe sovrascrivere i progressi più recenti di un altro dispositivo.
- Errori (token non valido, permesso mancante, limite di richieste, rete assente, gist non trovato): messaggio rosso, dati invariati.

## 4. Dati e sicurezza
- Chiave `localStorage` nuova: `saa_sync = {token, gist, at}` (`at` = `updated_at` del gist dopo l'ultimo caricamento o scaricamento di questo browser). Letta e scritta con `LS` (try/catch).
- `saa_sync` **non** è in `PDEF`: non finisce nel file esportato né nel gist, quindi il token non lascia mai il browser se non verso `api.github.com`.
- Il token ha solo il permesso sui gist: non può leggere né modificare i repository.
- Un gist segreto non è privato: chi ne conosce l'URL può leggerlo. Contiene solo id delle domande sbagliate, statistiche per argomento e punteggi, nessun dato personale.
- Il token fine-grained scade (GitHub propone 30 giorni): quando scade, il messaggio dice "token non valido o scaduto" e basta collegarne uno nuovo.
- Il service worker non intercetta le richieste ad `api.github.com` (origine diversa, non sono font), quindi non vengono mai messe in cache.

## 5. Criteri di accettazione
- [x] `tests/sync_test.py` (API di GitHub simulata, nessun token reale): token errato, collegamento con creazione del gist segreto, caricamento, conflitto con annullamento, scaricamento con conferma, file esportato senza token, errore 500, scollegamento, secondo dispositivo in tema scuro che trova il gist esistente senza sovrascriverlo, target touch ≥ 44 px, nessuno scroll orizzontale a 360 px.
- [x] Smoke, migration, PWA, progress ed exam test → OK.
