# Spec 001 — ID stabili per le domande

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/stable-ids`) |
| Data | 2026-12-04 |
| Backlog | SPEC.md §6, Fase 1, punto 2 |
| Problema collegato | SPEC.md §5.2 |
| Dipende da | nessuna spec |
| Sblocca | aggiunta, rimozione e riordino delle domande (verso 350–400), `refs` per domanda, export/import dei progressi |

## 1. Problema
Le domande di `public/bank.json` sono array posizionali senza identificatore. L'app identifica una domanda con la sua **posizione** nell'array (`it.i`, `B[i]`), e `localStorage.saa_wrong` salva quelle posizioni.

Quindi qualsiasi modifica all'ordine della banca (inserire una domanda in mezzo, cancellarne una, ordinarle per argomento) fa puntare gli errori salvati a **domande diverse**, senza segnalarlo. Oggi questo blocca la crescita della banca e qualunque pulizia dei contenuti.

Inoltre l'array posizionale è fragile da leggere e da modificare: `q[4]` non dice nulla, e aggiungere un campo (`refs`) cambierebbe la lunghezza dell'array, che `validate.py` controlla (`len(q) == 6`).

## 2. Obiettivi
1. Ogni domanda ha un `id` stabile che non cambia mai, anche se la domanda viene modificata o spostata.
2. `bank.json` passa da array posizionali a oggetti con campi nominati.
3. I progressi esistenti degli utenti (`saa_wrong`) vengono migrati senza perdite al primo avvio della nuova versione.
4. `validate.py` e i test coprono il nuovo formato e la migrazione.

## 3. Non obiettivi
- Non si cambia il **contenuto** delle domande (testo, opzioni, risposte, spiegazioni). Il riequilibrio delle 75 opzioni troppo lunghe è una spec separata.
- Non si compilano ancora i `refs` per domanda: si aggiunge solo il campo opzionale nello schema.
- Non si separa `index.html` in più file e non si introduce un build (Fase 2).
- Nessuna sincronizzazione tra dispositivi (Fase 3).
- `saa_topic` e `saa_hist` non cambiano: sono già indipendenti dagli indici (chiave = argomento, e lo storico non contiene riferimenti alle domande).

## 4. Soluzione

### 4.1 Nuovo formato di `bank.json`
Array di oggetti, nello stesso ordine di oggi:
```json
{
  "id": "q-0001",
  "domain": 2,
  "topic": "msg",
  "question": "An order service calls …?",
  "options": ["opt A", "opt B", "opt C", "opt D"],
  "answers": [0],
  "explanation": "Explanation …",
  "refs": ["https://docs.aws.amazon.com/…"],
  "updated": "2026-12-04"
}
```

| Campo | Tipo | Obbligatorio | Regole |
|---|---|---|---|
| `id` | string | sì | formato `q-NNNN` (4 cifre, zero iniziali); unico; **mai riusato** dopo una cancellazione |
| `domain` | int | sì | 1–4 |
| `topic` | string | sì | chiave esistente in `topics.json` |
| `question` | string | sì | inglese; le multi-answer finiscono con "(Choose two.)" |
| `options` | string[] | sì | 4 (single) o 5 (multi), senza duplicati |
| `answers` | int[] | sì | indici validi in `options`; 1 o 2 elementi |
| `explanation` | string | sì | inglese, ≥ 60 caratteri |
| `refs` | string[] | no | URL `https://` di docs.aws.amazon.com o aws.amazon.com |
| `updated` | string | sì | data ISO `YYYY-MM-DD` dell'ultima modifica sostanziale |

**Assegnazione degli ID:** la domanda in posizione `i` (0-based) della banca attuale riceve `q-{i+1:04d}`, quindi da `q-0001` a `q-0260`. Questa regola deterministica è ciò che rende possibile migrare `saa_wrong` (§4.3). Le domande nuove prendono il numero successivo al massimo esistente.

`updated` delle 260 domande migrate = data della migrazione.

### 4.2 Script di migrazione dei dati
Nuovo `tools/migrate_ids.py`, da eseguire **una volta**:
- legge `public/bank.json`; se trova già oggetti con `id` si ferma senza modificare nulla (idempotente);
- converte ogni array in oggetto secondo §4.1, mantenendo l'ordine;
- scrive il file con `ensure_ascii=False`, indentazione a 1 o 2 spazi, una domanda per blocco (diff leggibili);
- stampa il numero di domande convertite.

Al termine si esegue `validate.py`. Lo script resta nel repository come documentazione della migrazione.

### 4.3 Migrazione di `localStorage`
All'avvio, **dopo** aver caricato `bank.json` e **prima** di `home()`:

1. Legge `saa_ver` (nuova chiave). Se vale `2`, non fa nulla.
2. Legge `saa_wrong`. Se contiene numeri (formato vecchio), converte ogni indice `i` in `q-{i+1:04d}` e scarta gli indici che non corrispondono a un `id` presente nella banca.
3. Scrive `saa_wrong` con gli ID e `saa_ver = 2`.
4. Tutto dentro try/catch, come il resto di `LS`: se `localStorage` non è disponibile l'app funziona comunque, senza progressi.

Da quel momento `saa_wrong` contiene **solo ID**. All'avvio vanno ignorati, senza errori, gli ID che non esistono più nella banca (domande cancellate).

> Attenzione: la conversione indice → ID è corretta **solo** se la banca usata per assegnare gli ID ha lo stesso ordine di quella con cui l'utente ha salvato gli errori. Per questo la migrazione dei dati (§4.2) e quella di `localStorage` vanno rilasciate **insieme**, e nessuna domanda va riordinata o cancellata prima del rilascio.

### 4.4 Modifiche a `index.html`
- Accesso ai campi per nome invece che per posizione: `q[0]` → `q.domain`, `q[1]` → `q.topic`, `q[2]` → `q.question`, `q[3]` → `q.options`, `q[4]` → `q.answers`, `q[5]` → `q.explanation` (circa 25 occorrenze).
- Gli item della sessione (`S.items`) e le funzioni `startExam`, `startPrac`, `startWrong`, `track`, `home` lavorano con l'`id`, non con l'indice. Per l'accesso diretto si costruisce una mappa `BY_ID` (id → domanda) al caricamento.
- `home()` e `startWrong()` filtrano `saa_wrong` con `BY_ID[id]` invece di `B[i]`.
- Nessuna modifica visibile all'interfaccia.

### 4.5 Modifiche a `tools/validate.py`
- Accetta solo il nuovo formato. Se trova un array posizionale: errore "run tools/migrate_ids.py".
- Nuovi controlli: `id` presente, formato `q-\d{4}`, unico; `updated` data ISO valida; `refs`, se presente, lista di URL `https://` dei domini AWS ammessi; nessun campo sconosciuto.
- Tutti i controlli attuali restano (domini, argomenti, duplicati, opzioni, "Choose two", spiegazione, servizi dismessi, WARN sulla lunghezza, argomenti con meno di 3 domande).
- Aggiornare la docstring con il nuovo schema.

### 4.6 Documentazione
- `docs/SPEC.md` §4: nuovo modello dati, chiave `saa_ver`, `saa_wrong` con ID. §5.2: problema risolto. §6: spuntare la voce.
- `CLAUDE.md`, sezione "Dati utente": sostituire l'avvertenza sugli indici con la regola "gli ID non si cambiano e non si riusano".
- `docs/QUESTION-GUIDE.md`: per una domanda nuova serve il prossimo `id` libero e `updated`.

## 5. Test

### 5.1 Nuovo `tests/migration_test.py` (Playwright, server avviato)
Con `add_init_script` si prepara `localStorage` prima del caricamento:

| Caso | `localStorage` iniziale | Atteso |
|---|---|---|
| Formato vecchio | `saa_wrong=[0,5,259]` | `saa_wrong=["q-0001","q-0006","q-0260"]`, `saa_ver=2`, contatore "errori" = 3 |
| Indici fuori banca | `saa_wrong=[0,999,-1]` | `saa_wrong=["q-0001"]` |
| Già migrato | `saa_ver=2`, `saa_wrong=["q-0010"]` | invariato |
| ID inesistente | `saa_ver=2`, `saa_wrong=["q-9999","q-0002"]` | contatore = 1, nessun errore in console |
| Vuoto | nessuna chiave | `saa_ver=2`, contatore = 0, "Ripassa errori" disabilitato |
| JSON corrotto | `saa_wrong="not json"` | l'app parte, nessun `pageerror` |

Inoltre: rispondere in modo sbagliato a una domanda in pratica e verificare che in `saa_wrong` finisca il suo `id` (stringa `q-NNNN`), poi che "Ripassa errori" la proponga.

### 5.2 Test esistenti
- `tests/smoke_test.py` deve passare senza modifiche alla logica (tema chiaro e scuro, viewport mobile).

## 6. Criteri di accettazione
- [x] `bank.json` contiene 260 oggetti, ID da `q-0001` a `q-0260`, nello stesso ordine e con lo stesso contenuto di prima (verificabile confrontando i campi con la versione precedente).
- [x] `python3 tools/validate.py` → OK, con gli stessi 75 WARN di prima e nessuno nuovo.
- [x] `tools/migrate_ids.py` eseguito una seconda volta non modifica il file.
- [x] `python3 tests/smoke_test.py` → OK.
- [x] `python3 tests/migration_test.py` → OK su tutti i casi di §5.1.
- [x] Prova manuale: con un `saa_wrong` vecchio nel browser, dopo l'aggiornamento il numero di errori in home è lo stesso e "Ripassa errori" mostra le stesse domande di prima.
- [x] Prova manuale: esame completo (65 domande, timer, consegna) e ripasso di un argomento funzionano come prima.
- [x] Nessuno scroll orizzontale a 360 px, nessun cambiamento visivo.
- [x] Documentazione aggiornata (§4.6).

## 7. Rischi
| Rischio | Mitigazione |
|---|---|
| Riordino o cancellazione di domande prima del rilascio: la conversione indice → ID diventa sbagliata | Nessuna modifica ai contenuti finché questa spec non è rilasciata; fare tutto in un solo commit o PR |
| Browser con `index.html` vecchio in cache e `bank.json` nuovo (o viceversa) | L'app vecchia non trova `q[0]` e i filtri restituiscono zero domande, ma `localStorage` non viene toccato. Effetto temporaneo: basta ricaricare. Da rivedere con la PWA (Fase 2), che dovrà versionare la cache |
| Un utente usa la v1 dopo aver già migrato (per esempio l'artifact vecchio) | La v1 legge `saa_wrong` come indici e trova stringhe: `B["q-0001"]` è `undefined` e il filtro le scarta, quindi nessun crash. Accettabile |
| File JSON più grande (nomi dei campi ripetuti) | Circa +30–40 KB su 124 KB: trascurabile, e gzip lato hosting lo comprime |

## 8. Piano di lavoro
1. `git init` e commit dello stato attuale (punto di ripristino).
2. `tools/migrate_ids.py` → esecuzione → commit del nuovo `bank.json`.
3. `tools/validate.py` sul nuovo schema.
4. `index.html`: accesso per nome, `BY_ID`, migrazione di `localStorage`.
5. `tests/migration_test.py`.
6. Validate, smoke, migration test, prove manuali.
7. Documentazione (§4.6).

## 9. Decisioni
- Indentazione di `bank.json`: **1 spazio**, un oggetto per blocco (diff leggibili). Deciso il 2026-12-04.
- `updated` per le 260 domande esistenti: **data della migrazione**. Deciso il 2026-12-04.

## 10. Note di implementazione
- In `index.html` le domande si leggono con `Q(it)` / `BY_ID[id]`; `wrongIds()` legge `saa_wrong` scartando id sconosciuti e valori non validi; `migrateLS()` gira una volta dopo il caricamento della banca.
- Caso in più rispetto a §5.1, coperto dal test: un `saa_wrong` che è JSON valido ma non un array (`{"a":1}`) viene ignorato senza errori.
- Con `saa_ver=2` gli id sconosciuti restano in `saa_wrong` (non contati né proposti) finché la domanda non viene risposta di nuovo: `track()` riscrive la lista partendo da `wrongIds()`, quindi li elimina al primo salvataggio.
- Prova manuale automatizzata a 360 px: esame completo 65 domande (20/17/15/13), timer 130:00, consegna, punteggio, storico; pratica sull'argomento vpc. Nessun errore JS, nessuno scroll orizzontale.
