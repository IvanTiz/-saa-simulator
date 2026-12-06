# Spec 014 — Quiz dell'utente: 20 domande e modello di stile

| Voce | Valore |
|---|---|
| Stato | Completata — 20 domande, totale 573 (branch `feature/pdf-quiz-20`) |
| Data | 2026-12-06 |
| Backlog | SPEC.md §6, Fase 1 |
| Dipende da | spec 006 (scenari lunghi), spec 013 (argomenti scelti) |

## 1. Problema
L'utente ha scritto un quiz di 20 domande originali (PDF "Quiz AWS Solutions Architect — 20 domande", 2026-12-06) su S3, rete, messaggistica, costi e identità, e chiede di inserirle nel simulatore e di usarne lo stile come base per le domande.

Le domande del PDF hanno scenari di 25–55 parole e alcune opzioni molto corte, mentre la banca richiede 50–90 parole (spec 006) e opzioni bilanciate (R1–R4, spec 002). Scelta dell'utente: **adattare le domande alle regole** mantenendo concetto, risposta e tono, e aggiungere il quiz alla `QUESTION-GUIDE.md` come modello di stile.

## 2. Contenuto (q-0554 – q-0573, nell'ordine del PDF)
| PDF | id | Concetto | Argomento / dominio |
|---|---|---|---|
| 1 | q-0554 | S3 Transfer Acceleration da più continenti | s3 / 3 |
| 2 | q-0555 | Athena su CSV in S3 | data / 3 |
| 3 | q-0556 | aws:PrincipalOrgID nella bucket policy | s3 / 1 |
| 4 | q-0557 | gateway endpoint S3 senza NAT | vpc / 4 |
| 5 | q-0558 | EFS condiviso dietro ALB | files / 2 |
| 6 | q-0559 | 120 TB con link internet saturo (**rivista**, vedi §3) | files / 3 |
| 7 | q-0560 | fan-out SNS → SQS | msg / 2 |
| 8 | q-0561 | SQS + Auto Scaling sul backlog per istanza | msg / 2 |
| 9 | q-0562 | S3 File Gateway SMB + lifecycle | files / 3 |
| 10 | q-0563 | SQS FIFO con message group per evento | msg / 2 |
| 11 | q-0564 | sito serverless per picchi settimanali | edge / 3 |
| 12 | q-0565 | S3 Intelligent-Tiering | s3 / 4 |
| 13 | q-0566 | lifecycle verso Glacier Deep Archive | s3 / 4 |
| 14 | q-0567 | Cost Explorer per tipo di istanza | cost / 4 |
| 15 | q-0568 | SQS tra Lambda e RDS con concorrenza limitata | msg / 2 |
| 16 | q-0569 | AWS Config con regole gestite per S3 | mon / 1 |
| 17 | q-0570 | condivisione di un dashboard CloudWatch per email | mon / 1 |
| 18 | q-0571 | IAM Identity Center con AWS Managed Microsoft AD e trust | iam / 1 |
| 19 | q-0572 | Global Accelerator + NLB per UDP | edge / 2 |
| 20 | q-0573 | RDS: snapshot ed eliminazione invece dello stop | db / 4 |

## 3. Correzioni rispetto al PDF
- **Domanda 6:** la risposta del PDF era Snowball Edge, che non è più disponibile ai nuovi clienti (regola del progetto: mai come risposta corretta). Lo scenario ora ha un Direct Connect da 10 Gbps con capacità libera e la risposta è DataSync con VPC service endpoint; Snowball Edge resta come distrattore, con la nota nella spiegazione. AWS Data Transfer Terminal è stato scartato: è riservato ai clienti Enterprise Support.
- **Domanda 13:** le transizioni lifecycle verso Standard-IA e One Zone-IA richiedono oggetti di almeno 30 giorni, quindi "dopo 14 giorni" non era configurabile; lo scenario usa 30 giorni.
- **Domanda 16:** dal 2023 la cifratura predefinita dei bucket S3 non si può disattivare (SSE-S3 è sempre attiva); lo scenario parla di cifratura con chiavi KMS (regola gestita `s3-default-encryption-kms`).
- **Domanda 18:** aggiunte due foreste AD: AWS Managed Microsoft AD è l'opzione indicata dalla doc per più domini o foreste, e IAM Identity Center richiede un trust bidirezionale.
- **Domanda 20:** run di 5 giorni al mese invece di 3 giorni a trimestre, per non duplicare q-0551.
- Distrattori allungati dove violavano R1/R4 (es. "Buy more on-premises disks.", "Each service polls a REST API on the producer.").

## 4. Note
- Sovrapposizioni volute (varianti sugli argomenti deboli): q-0570 con q-0549 (dashboard CloudWatch per email), q-0573 con q-0551 (RDS fermata 7 giorni), q-0556 con q-0547 (PrincipalOrgID rispetto a PrincipalOrgPaths).
- Per dominio nel blocco: 5/7/4/4 (totale 175/143/144/111). Parole per testo: 54–71. La giusta è la più lunga in 8 domande su 20; nella banca il 25%.

## 5. Criteri di accettazione
- [x] `validate.py` → OK, zero WARN.
- [x] `compare_bank.py main` → OK (20 aggiunte, 0 modificate).
- [x] `check_refs.py` → OK (570 URL).
- [x] Smoke, migration, PWA, progress ed exam test → OK.
