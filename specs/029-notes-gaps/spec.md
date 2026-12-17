# Feature Specification: Lacune dagli appunti personali

**Feature Branch**: `feature/notes-gaps`

**Created**: 2026-12-17

**Status**: Done

**Input**: "riprendi" → "procedi" sulla proposta: confrontare gli appunti di studio dell'utente (`AWS-EXAMPREP.txt`, file personale non versionato) con banca, mini-lezioni e glossario, coprire i concetti poco presenti e correggere gli errori degli appunti.

## Contesto

A circa due settimane dall'esame l'utente prende appunti propri (CloudFormation, caching, Aurora/RDS, Session Manager, CloudFront, VPC endpoint, flow log, SG/NACL, S3, Storage Gateway, ACM/KMS, DR, WorkSpaces, Fargate/EKS/ECS, EFS). Il confronto con la banca (764 domande) ha dato:

| Concetto degli appunti | Copertura prima | Esito |
|---|---|---|
| ACM (certificati in transito) | 0 domande con ACM nella risposta giusta | domanda nuova |
| CloudFront per contenuti dinamici | 0 domande | domanda nuova + FAQ |
| Scaling sulla coda SQS | 2 risposte | domanda nuova |
| EFS da un VPC in peering (IP del mount target) | 0 domande | domanda nuova |
| Read replica RDS contro standby Multi-AZ | 5 risposte | domanda nuova + FAQ |
| Regole di default di SG e NACL | 4 risposte | domanda nuova + FAQ |
| Amazon WorkSpaces | 0, non è nell'elenco in scope della guida | solo FAQ |
| Gateway/interface endpoint, flow log, pilot light/warm standby, Fargate/EKS/ECS, DAX, global tables, Storage Gateway | già coperti (≥ 10 domande) | nessuna azione |

Errori trovati negli appunti e verificati sulla doc AWS (17/12/2026):
- "SG: non blocca, apre tutto di default" → un security group nuovo **non ha regole in entrata** e permette tutto in uscita (security-group-rules.html).
- "CloudFront solo contenuti statici" → CloudFront distribuisce **contenuti statici e dinamici** (Introduction.html).
- "RDS: 5 repliche e NON copia i dati" → fino a **15** read replica per istanza (quote RDS; per Oracle 5 sono solo un consiglio), con copia **asincrona** dei dati (USER_ReadRepl.html).
- "Aurora: 6 AZ" → copie del volume in **3 AZ**, fino a 15 Aurora Replicas (Aurora.Overview).
- WorkSpaces: non è nell'elenco in scope della guida SAA-C03 (né in quello fuori scope).

## Requisiti

- **FR-001** 6 domande nuove `q-0971`–`q-0976`, originali (superano `tools/originality.py`), con `kind`, `qual`, `task`, `pat`, `refs` verificati, mini-lezione e spiegazione di studio.
- **FR-002** 4 FAQ nuove `f-024`–`f-027` in italiano che correggono gli errori degli appunti, collegate a glossario e confronti.
- **FR-003** Nessuna modifica a domande esistenti (`compare_bank.py main` → 0 modificate), nessun dato utente nuovo, nessuna modifica a codice dell'app.
- **FR-004** Gli appunti dell'utente restano fuori dal repository.

## Criteri di successo

- `validate.py` OK senza WARN; `check_refs.py` OK; `lesson_stamp.py` e `study_stamp.py` senza voci da rileggere.
- `tests/notes_test.py`: ogni domanda nuova si pratica e mostra spiegazione, mini-lezione e spiegazione di studio; le 4 FAQ compaiono nel glossario; nessuno scroll orizzontale a 360 px, temi chiaro e scuro.
- Tutti gli altri test passano.
