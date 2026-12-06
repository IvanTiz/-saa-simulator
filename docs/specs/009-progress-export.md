# Spec 009 — Esporta e importa i progressi

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/progress-export`) |
| Data | 2026-12-06 |
| Backlog | SPEC.md §6, Fase 2, punto 3 |
| Dipende da | spec 001 (errori salvati come `id`), spec 008 (PWA: l'app installata ha un suo `localStorage`) |

## 1. Problema
Storico, errori e statistiche per argomento stanno solo nel `localStorage` del browser. Se l'utente passa dal telefono al PC, cambia browser, installa l'app come PWA (su iOS l'app installata ha un archivio separato da Safari) o svuota i dati del sito, perde tutti i progressi.

## 2. Obiettivi
1. **Esporta**: un pulsante in home scarica un file JSON con tutti i progressi.
2. **Importa**: un pulsante in home carica quel file su un altro dispositivo o browser e ripristina i progressi.
3. Un file non valido (non JSON, di un'altra app, troppo grande, struttura errata) viene rifiutato con un messaggio chiaro e **non modifica** i dati esistenti.

## 3. Non obiettivi
- Nessuna sincronizzazione automatica e nessun backend (è la Fase 3).
- Nessuna **fusione** dei dati: l'import sostituisce i progressi attuali. Fondere le statistiche (`saa_topic` conta corrette/totali) le gonfierebbe se lo stesso file venisse importato due volte, e lo storico salva la data senza l'anno, quindi non si può ordinare in modo affidabile tra dispositivi.
- Nessuna condivisione diretta (Web Share API): il file si scarica e l'utente lo invia come preferisce (mail, cloud, cavo).

## 4. Soluzione
### 4.1 Formato del file
Nome: `saa-progressi-AAAA-MM-GG.json`.
```json
{
  "app": "saa-c03-simulator",
  "format": 1,
  "exported": "2026-12-06T10:30:00.000Z",
  "data": {
    "saa_ver": 2,
    "saa_wrong": ["q-0012", "q-0345"],
    "saa_topic": {"s3": {"c": 14, "n": 20}},
    "saa_hist": [{"t": "06/12 10:20", "m": "Esame", "c": 50, "n": 65, "s": 792}]
  }
}
```
`format` cambia solo se cambia la struttura di `data`.

### 4.2 Validazione all'import
Il file viene rifiutato per intero (nessuna modifica a `localStorage`) se:
- è più grande di 1 MB o non è JSON;
- `app` non è `"saa-c03-simulator"` oppure `format` non è `1`;
- `saa_ver` non è `2`;
- `saa_wrong` non è un array di stringhe;
- `saa_topic` non è un oggetto di `{c, n}` interi con `0 ≤ c ≤ n`;
- `saa_hist` non è un array di oggetti con `t` e `m` stringhe e `c`, `n`, `s` numeri.

Gli `id` sconosciuti in `saa_wrong` (domande cancellate o file più recente della banca) e gli argomenti sconosciuti in `saa_topic` vengono **mantenuti**: l'app li ignora già in lettura (`wrongIds()`, filtro `T[k]` in home) e tornano utili se la banca si aggiorna. Lo storico viene troncato a 30 voci, come in `finish()`.

### 4.3 Interfaccia (home)
Sezione "I tuoi progressi" sotto lo storico, prima della nota finale:
- **Esporta progressi**: scarica il file (Blob + `<a download>`, funziona anche su iOS 13+ e in PWA).
- **Importa progressi**: apre la scelta file (`<input type="file" accept=".json,application/json">`). Se il file è valido compare una conferma (stile `.confirm`) con il contenuto del file: errori da ripassare, tentativi nello storico e data di esportazione, più l'avviso che i progressi attuali verranno sostituiti. **Annulla** non tocca nulla; **Sostituisci** scrive i dati e aggiorna la home.
- Un messaggio (`role="status"`) conferma l'esportazione, l'importazione o spiega l'errore.
- Target touch ≥ 44 px; nessuno scroll orizzontale a 360 px.

La nota finale della home ricorda che i dati restano nel browser e si possono spostare con Esporta/Importa.

## 5. Test
Nuovo `tests/progress_test.py` (Playwright, server avviato, viewport mobile):
- con progressi di prova in `localStorage`, **Esporta** scarica un file con nome e struttura di §4.1 e gli stessi dati;
- in un contesto nuovo (browser "pulito") l'import di quel file, dopo la conferma, ripristina `localStorage` e la home mostra gli errori e lo storico;
- **Annulla** nella conferma non modifica i dati;
- file non validi (non JSON, `app` sbagliata, `format` 2, `saa_wrong` con numeri, `c > n` in `saa_topic`, file > 1 MB) mostrano un errore e lasciano i dati invariati;
- nessun `pageerror`; i pulsanti sono alti almeno 44 px e non c'è scroll orizzontale a 360 px.

## 6. Criteri di accettazione
- [x] `tests/progress_test.py` → OK.
- [x] `smoke_test.py`, `migration_test.py` e `pwa_test.py` → OK.
- [x] `validate.py` → OK.
- [x] Documentazione (README, CLAUDE.md, SPEC.md) aggiornata.

## 7. Note di implementazione
- Codice in `index.html`: `PDEF` (chiavi e valori di default), `exportProg()`, `parseProg()` (validazione, restituisce i dati ripuliti dei campi estranei), `importProg()` (conferma e scrittura). Dopo la scrittura i dati vengono riletti: se il browser non salva (archivio pieno o bloccato) compare un errore.
- Il pulsante Importa resta disabilitato finché la banca non è caricata: serve per contare solo gli errori su domande esistenti.
- Prove di mutazione: senza il controllo `c ≤ n`, senza il limite di 1 MB o con Annulla che scrive comunque i dati, `progress_test.py` fallisce con un messaggio chiaro.
- Testo della conferma provato a 360 px nei temi chiaro e scuro, con singolare e plurale ("1 tentativo", "2 errori").
