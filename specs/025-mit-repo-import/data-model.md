# Data model — Spec 025

## Provenienza (comune)

| Campo | Dove | Regole |
|---|---|---|
| `origin` | Question (bank.json), Card (cards.json), Pattern (learn.json), Lab (labs.js) | opzionale; unico valore ammesso oggi `"mit-saa-c03"`; se presente l'app mostra "Adattata da: repository open SAA-C03 (MIT)" con link a `credits.txt` |

Per gli schemi la provenienza è nella didascalia dello schema (testo fisso nel diagramma o nella lezione).

## Question — domande nuove

Regole esistenti della banca + `origin` + id nel blocco riservato **`q-0901`–`q-0999`** (research R3). Mini-lezione obbligatoria (spec 023). `kind`/`qual` se la spec 024 è su main.

## Card — carte nuove

`{id, topic, front, back, refs, origin?}`: id dal prossimo libero (`c-129`…), regole della spec 021; le carte mnemoniche hanno il fronte "How to remember: <confusione>" e il retro "<regola> — <mnemonica>".

## Pattern — `learn.patterns["p-NNN"]`

| Campo | Tipo | Lingua | Regole |
|---|---|---|---|
| `group` | enum | — | `security`, `resilience`, `performance`, `cost`, `networking`, `data` |
| `req` | str | EN | requisito come appare negli scenari, ≤ 120 |
| `arch` | str | EN | architettura di riferimento, ≤ 200 |
| `svc` | list[str] | — | ≥ 1; chiave di glossario esistente o `text:<nome>` |
| `trap` | str | IT | trappola tipica, ≤ 200 |
| `cmp` | list[str] | — | opzionale; confronti esistenti |
| `refs` | list[str] | — | ≥ 1 URL ufficiale |
| `origin` | str | — | `mit-saa-c03` |

Id `p-NNN` unico, mai riusato; validazione in `tools/learn_check.py` (ERROR su campi, enum, collegamenti, refs; WARN su lunghezze).

## Checklist pre-esame — `localStorage.saa_check`

`{ "<periodo>.<voce>": true }`, periodi `w2`, `w1`, `d1`, `d0`; nuova chiave in `PDEF` (default `{}`), accettata da `parseProg()` solo come oggetto di booleani con chiavi note; esportata, importata e sincronizzata; un file senza `saa_check` resta valido; `format` resta 1.

## Percorso di studio (derivato, non salvato)

`left` (giorni all'esame) → `path`: `full` (> 28), `fast` (7–28), `ultra` (2–6), `light` (1), `day` (0), `none` (nessuna data o data passata). Regola FR-014: con `left` ≤ 2 (ultime 48 ore, quindi anche `ultra` a 2 giorni) il piano non propone argomenti nuovi.

## Lab — `public/labs.js`

| Campo | Regole |
|---|---|
| `id` | uno di `iam`, `sgnacl`, `cidr`, `dr`, `alarm`, `buy`, `transfer`, `athena`, `kinesis` (stabili) |
| `topic` | argomento dell'atlante collegato |
| `title`, `rule` | titolo (IT) e regola d'esame (EN) |
| `refs` | ≥ 1 URL ufficiale |
| `run(input)` | funzione pura → `{result, steps[]}` |
| `origin` | `mit-saa-c03` |

Casi di prova: `tests/lab_cases.json` `[{lab, input, expect, ref}]`, ≥ 3 per laboratorio.
