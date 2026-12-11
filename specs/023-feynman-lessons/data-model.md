# Data model — Spec 023 Lezioni Feynman

Tutte le entità stanno in `public/learn.json` (formato esatto: [contracts/learn-json.md](contracts/learn-json.md)). Nessun dato utente nuovo.

```text
Topic (topics.json) 1 ──── 0..1 TopicLesson ──── * Comparison
GlossaryEntry ──┬── * Feature   ──┬── * Relation → GlossaryEntry
                ├── * Mapping     └── * Comparison, * Topic
FaqItem ──── * GlossaryEntry, * Comparison, * Topic
Question (bank.json) 1 ── 0..1 MiniLesson ──┬── 1 Topic (quello della domanda)
                                            ├── * Comparison
                                            └── * Flashcard (cards.json)
```

## TopicLesson — `learn.topics[<topic>]`

| Campo | Tipo | Lingua | Regole |
|---|---|---|---|
| `idea` | str | IT | obbligatorio, ≤ 280 caratteri: l'argomento in una frase semplice |
| `analogy` | str | IT | obbligatorio, ≤ 320: paragone quotidiano |
| `how` | str | IT | obbligatorio se l'argomento ha uno schema in `diagrams.js`, ≤ 500: come leggere lo schema |
| `cmp` | list[str] | — | id di confronti esistenti; può essere vuota solo se `nocmp` spiega perché |
| `nocmp` | str | IT | opzionale, solo con `cmp` vuota |
| `rules` | list[str] | EN | 3–8 regole "keyword → servizio", ≤ 160 ciascuna |
| `traps` | list[str] | IT | ≥ 2, ≤ 240 ciascuna |
| `sum` | list[str] | EN | 2–8 righe, ≤ 90 ciascuna |
| `refs` | list[str] | — | opzionale: URL ufficiali in più rispetto a `topics.json[topic].l` |
| `gl` | list[str] | — | opzionale: chiavi di schede del glossario esistenti (pulsanti "Glossario: …") |

Chiave = argomento esistente in `topics.json` (le 22 chiavi). Fonti minime: `l` di topics.json (già ≥ 1 per argomento).

## Comparison — `learn.compare["k-NNN"]`

| Campo | Tipo | Lingua | Regole |
|---|---|---|---|
| `t` | str | EN | titolo, es. "Logging and monitoring: who records what" |
| `rows` | list[[str,str,str,str]] | EN | ≥ 2 righe, 4 celle non vuote, nell'ordine delle intestazioni fisse dell'interfaccia (contracts/ui.md §2); prima cella = nome ufficiale del servizio/funzione |
| `rule` | str | EN | regola d'esame finale, ≤ 200 |
| `topics` | list[str] | — | ≥ 1 argomento esistente (dove compare nell'atlante) |
| `refs` | list[str] | — | ≥ 1 URL https su docs.aws.amazon.com o aws.amazon.com |

Id `k-NNN`: unico, **mai cambiato né riusato** (come `q-` e `c-`). `validate.py` stampa il prossimo libero.

## MiniLesson — `learn.questions["q-NNNN"]`

| Campo | Tipo | Lingua | Regole |
|---|---|---|---|
| `simple` | str | IT | obbligatorio, ≤ 420: il concetto in parole semplici, analogia se aiuta |
| `kw` | list[{t, m}] | t EN, m IT | 2–5; `t` compare nel testo della domanda (confronto senza maiuscole/minuscole); `m` ≤ 120 |
| `req` | str | IT (+ qualificatore EN) | obbligatorio, ≤ 260; se la domanda contiene un qualificatore in maiuscolo (MOST, LEAST, BEST…) deve citarlo |
| `why` | str | IT | obbligatorio, ≤ 320; per "Choose two" copre entrambe le risposte |
| `no` | {str(int): str} | IT | chiavi = esattamente gli indici delle opzioni **non** in `answers`; ogni testo ≤ 220 e nomina la confusione |
| `rule` | str | EN | obbligatorio, ≤ 160 |
| `cmp` | list[str] | — | opzionale; id di confronti esistenti |
| `cards` | list[str] | — | opzionale; id `c-NNN` esistenti in cards.json |
| `gl` | list[str] | — | opzionale; chiavi di schede del glossario esistenti |
| `h` | str | — | 8 caratteri esadecimali: impronta della domanda (vedi sotto) |
| `updated` | str | — | data ISO |

Chiave = id esistente in `bank.json`. Fonti = `refs` della domanda (non duplicati). Il collegamento all'argomento è implicito (`topic` della domanda).

**Impronta `h`**: `sha1(question + "\n" + "\n".join(options) + "\n" + ",".join(answers))[:8]` (UTF-8). Calcolata da `tools/lesson_stamp.py`.

**Limite complessivo**: somma delle lunghezze di `simple`, `kw[].m`, `req`, `why`, `no`, `rule` ≤ 1.600 caratteri.

## GlossaryEntry — `learn.glossary[<key>]`

Chiave: slug minuscolo `[a-z0-9-]+` (es. `vpc`, `efs`, `cloudtrail`, `fsx-windows`), **mai cambiata né riusata**.

| Campo | Tipo | Lingua | Regole |
|---|---|---|---|
| `name` | str | EN | nome ufficiale AWS ("Amazon EFS", "AWS CloudTrail"); unico |
| `short` | str | EN | opzionale: sigla/nome breve per la Sintesi ("EFS") |
| `cat` | enum | — | `compute, storage, database, networking, security, monitoring, integration, analytics, migration, management, cost` |
| `model` | enum | — | `serverless, managed, self-managed` |
| `scope` | enum | — | `global, regional, az` |
| `one` | str | EN | sintesi dopo la freccia, ≤ 60 ("Network Traffic", "Shared NFS file system for Linux") |
| `has` | list[str] | EN | 2–8, ≤ 120 ciascuna: cosa ha |
| `hasnt` | list[str] | EN | 1–6, ≤ 120: cosa non ha / non fa |
| `feat` | list[{n, one, alias?}] | EN | 0–10; `n` nome della funzionalità, `one` sintesi ≤ 60, `alias` list[str] per la ricerca |
| `rel` | list[{r, to}] | — | `r` ∈ `alt` (alternativa), `with` (si usa con), `confused` (spesso confuso con), `partof` (fa parte di); `to` = chiave di scheda esistente **oppure** `"text:<nome>"` per un servizio senza scheda |
| `tips` | list[str] | IT (termini EN) | 1–6, ≤ 200: "Trucco per l'esame" |
| `map` | list[{req, path}] | req IT, path EN | ≥ 1; `path` 2–5 elementi, il primo = `name` (o il servizio padre) |
| `notes` | list[str] | IT | 0–4, ≤ 240 |
| `topics` | list[str] | — | ≥ 1 argomento esistente |
| `cmp` | list[str] | — | opzionale, confronti esistenti |
| `refs` | list[str] | — | ≥ 1 URL ufficiale |
| `st` | enum | — | `active` (default) o `closed` (dismesso / chiuso ai nuovi clienti) |

## FaqItem — `learn.faq["f-NNN"]`

| Campo | Tipo | Lingua | Regole |
|---|---|---|---|
| `q` | str | IT | la domanda di ragionamento, ≤ 140 |
| `a` | str | IT (termini EN) | risposta breve, ≤ 600 |
| `see` | list[str] | — | ≥ 1 tra chiavi del glossario e id di confronti |
| `topics` | list[str] | — | ≥ 1 argomento esistente |

Id `f-NNN` unico, mai riusato. (Il campo `gl` di MiniLesson e TopicLesson è nelle rispettive tabelle.)

## Markup nei testi

Solo `**grassetto**` e `` `code` ``; nessun HTML. L'app fa l'escape e poi converte questi due segni.

## Regole di validazione (validate.py)

| Controllo | Livello |
|---|---|
| `learn.json` assente | nessun errore (funzione disattivata), stampa "learn.json: assente" |
| struttura, campi obbligatori, tipi, campi sconosciuti | ERROR |
| chiave di `topics` non in topics.json; chiave di `questions` non in bank.json | ERROR |
| id confronto non conforme / duplicato; `cmp`/`cards` verso id inesistenti | ERROR |
| `no` con chiavi diverse dalle opzioni sbagliate | ERROR |
| keyword non presente nel testo della domanda | ERROR |
| `h` diverso dall'impronta attuale | ERROR ("mini-lezione da rileggere: la domanda è cambiata") |
| `refs` dei confronti non validi | ERROR |
| domanda con id ≥ `q-0627` senza mini-lezione | ERROR |
| qualificatore della domanda non citato in `req` | WARN |
| lunghezze oltre i limiti, conteggi `rules`/`traps`/`sum` fuori intervallo | WARN |
| servizio di `RETIRED` nella `rule` o come prima cella di un confronto senza la parola "retired"/"closed" | WARN |
| glossario: campi, enum, chiavi slug, `name` unico, `rel.to`/`see`/`gl`/`cmp`/`topics` verso elementi esistenti, `refs` validi, `map.path` 2–5 | ERROR |
| glossario: `st: closed` citato in un `tips` come scelta senza nota; lunghezze/conteggi fuori intervallo | WARN |
| FAQ: id `f-NNN` non conforme/duplicato, `see` vuoto o inesistente | ERROR |
| copertura | stampa `lessons: N/M` e per argomento; `glossary: N schede · copertura risposte X%` e i 10 servizi più citati senza scheda; `faq: N` e prossimo id `f-NNN` |

## Stati

Una mini-lezione è **valida** (mostrata) o **da rileggere** (`h` diverso → validate blocca la consegna). Nell'app non esiste uno stato intermedio: se una voce non supera il controllo a runtime (tipi sbagliati), si mostra la spiegazione attuale.
