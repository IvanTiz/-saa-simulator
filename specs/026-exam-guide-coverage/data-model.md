# Data model — Spec 026

## Guide catalogue — `public/guide.json` (nuovo)

```json
{
  "source": "https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html",
  "read": "2026-12-12",
  "tasks": [{"id": "2.2", "domain": 2, "title": "Design highly available and/or fault-tolerant architectures"}],
  "concepts": [{"id": "dr-pilot-light", "task": "2.2", "name": "DR: pilot light", "re": "pilot light", "min": 3}],
  "services": [{"name": "Amazon Polly", "re": "Polly", "cat": "Machine Learning", "status": "active"},
               {"name": "AWS Proton", "re": "Proton", "cat": "Management and Governance", "status": "exception",
                "why": "End of support on October 7, 2026"}]
}
```

| Campo | Regole |
|---|---|
| `source`, `inscope`, `read` | URL della guida e della lista in scope, **inglesi** (mai `/it_it/`), e data di lettura (YYYY-MM-DD) |
| `tasks[]` | esattamente 14: `id` `^[1-4]\.[1-5]$`, `domain` = prima cifra di `id`, `title` inglese ufficiale |
| `concepts[]` | `id` slug unico; `task` esistente; `name` (EN); `re` regex valida, cercata senza distinguere maiuscole e minuscole su domanda + risposta giusta; `min` ≥ 1 (default 3) |
| `services[]` | `name` dalla lista in scope inglese; `re` regex valida (case-sensitive, per sigle come `KMS`); `cat` categoria della guida; `status` `active` o `exception`; `why` obbligatorio se `exception` |

## Question — `public/bank.json` (campo nuovo)

| Campo | Regole |
|---|---|
| `task` | obbligatorio; uno degli `id` di `guide.json` `tasks`; il suo dominio è uguale a `domain` della domanda |

Il resto è invariato. Cambiare `task` non tocca `id`, `answers`, `domain`, `topic` (verifica con `compare_bank.py main`). Domande nuove: da `q-0925`, con `kind`, `qual`, `task`, mini-lezione in `learn.json`.

## Retired list — `tools/validate.py`

`RETIRED` riceve `"Proton"` (fine del supporto il 7/10/2026).

## Statistica per task (derivata, non salvata)

`{task: {c, n, seen}}` calcolata a ogni apertura delle statistiche da `saa_q` (`n` risposte date, `c` giuste per id) e da `task` di ogni domanda. Nessuna chiave nuova in `localStorage`, `PDEF` e `format` del file di esportazione invariati.

## Glossary entry / Flashcard

Schemi esistenti (spec 021, 023), nessun campo nuovo. Schede nuove per i servizi `active` della tabella 4 di `audit.md` che non hanno una scheda; flashcard da `c-129` (o dal prossimo libero dopo la spec 025).
