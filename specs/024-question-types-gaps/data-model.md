# Data model — Spec 024

## Question (bank.json) — campi nuovi

| Campo | Tipo | Regole |
|---|---|---|
| `kind` | enum | obbligatorio: `service` (scelta del servizio), `qualifier` (architettura con qualificatore), `config` (lettura di policy e configurazioni), `troubleshoot`, `migration` (migrazione e ibrido), `concept` (concetto e principio) |
| `qual` | enum | obbligatorio: `cost`, `overhead`, `secure`, `available`, `performance`, `fastest`, `none` |
| `answers` | list[int] | ora 1, 2 **o 3** elementi |
| `options` | list[str] | 4 (singola), 5 (scegli 2), **6 (scegli 3)**: scelta del simulatore per uniformità (la exam guide dice "five or more"), quindi più restrittiva della spec FR-010 |

Etichette italiane (interfaccia): service "Scelta del servizio" · qualifier "Architettura con qualificatore" · config "Policy e configurazioni" · troubleshoot "Troubleshooting" · migration "Migrazione e ibrido" · concept "Concetto e principio". Qualificatori mostrati in inglese: MOST cost-effective · LEAST operational overhead · MOST secure · Highly available · Best performance · Fastest / least effort · (nessuno).

**Formato** (derivato, non salvato): `len(answers)` → singola / scegli 2 / scegli 3.

### Regole di validazione (validate.py)

| Controllo | Livello |
|---|---|
| `kind`, `qual` mancanti o fuori elenco | ERROR |
| 2 risposte senza "(Choose two.)" o con opzioni ≠ 5; 3 risposte senza "(Choose three.)" o con opzioni ≠ 6 | ERROR |
| `qual` ≠ `none` ma nessuna formula del qualificatore nel testo (pattern per qualificatore, come in research R5) | WARN |
| testo con MOST/LEAST in maiuscolo ma `qual` = `none` | WARN |
| `kind` = `config` senza elemento di configurazione nel testo (JSON, CIDR, route table, policy, regola) | WARN |
| distribuzione stampata: per `kind`, per `qual`, per formato, per dominio | info |

## Gap (report)

| Campo | Contenuto |
|---|---|
| nome | concetto o servizio (es. "AWS Data Transfer Terminal", "Aurora custom endpoint") |
| area | una delle 9 aree di research R2 |
| priorità | alta / media / bassa |
| fonte | TD, esempi AWS, entrambe |
| stato | aperta / chiusa |
| domande | id che la coprono |

Vive in `specs/024-question-types-gaps/report.md` (tabella), senza testo dei set.

## Progressi utente

Nessun campo nuovo. Statistiche per tipo = `saa_q[id].n` e `.c` sommati per `kind` della domanda.
