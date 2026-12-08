# Spec 017 — Tips & tricks d'esame dal materiale dell'utente

| Voce | Valore |
|---|---|
| Stato | Completata — 13 domande, totale 586 (branch `feature/exam-tips`) |
| Data | 2026-12-08 |
| Backlog | SPEC.md §6, Fase 1 |
| Dipende da | spec 014 (modello di stile), spec 012 (revisione con filtri) |

## 1. Problema
L'utente ha raccolto materiale di studio in una cartella locale ("S3 Intelligent Tiering", 2026-12-08): 15 slide del corso Architecting on AWS (Intelligent-Tiering, classi S3, chiavi DynamoDB, DAX, EBS, policy IAM, permissions boundaries, placement groups, Local Zones, pilastri Well-Architected), un PDF sulla strategia d'esame ("Mastering Your Cloud Certification: A Strategic 3-Round Method") e 26 screenshot di domande del set di pratica ufficiale AWS, con le note sugli errori fatti. Chiede di usarlo per tips & tricks, domande, concetti e schemi.

## 2. Regole applicate
- **Niente copia:** le slide del corso e le domande del set ufficiale sono protette; nel repository vanno solo concetti riscritti. Le domande nuove hanno scenari, opzioni e spiegazioni originali; nessuno screenshot è salvato.
- **Solo i buchi:** la banca copriva già gran parte dei concetti (DAX, FIFO, pilot light, Aurora Serverless v2, Parquet, Kinesis, security group a catena, Local Zones…). Le domande nuove coprono gli angoli mancanti, in particolare l'errore segnato dall'utente: documenti "returned immediately" messi in Glacier Flexible Retrieval.
- **Valori verificati:** tier di Intelligent-Tiering (30/90 giorni automatici, archivi opzionali 90+/180+, 128 KB), termination policy predefinita, limiti EBS (gp3 a 80.000 IOPS e 64 TiB dal 26/09/2025, già in vigore da più di 3 mesi), Multi-Attach (io1/io2, 16 istanze Nitro, stessa AZ).

## 3. Domande (q-0574 – q-0586)
| id | Concetto | Argomento / dominio |
|---|---|---|
| q-0574 | Intelligent-Tiering: lettura dopo 100 giorni (ms, niente retrieval fee, torna in Frequent) | s3 / 4 |
| q-0575 | "returned immediately" + multi-AZ → S3 Standard, non Glacier Flexible né Multi-Attach | s3 / 2 |
| q-0576 | chiave composta e GSI per una classifica (GameTitle + TopScore) | ddb / 3 |
| q-0577 | tracking con minimo TCO: DynamoDB on-demand + GSI + TTL | ddb / 4 |
| q-0578 | termination policy predefinita: AZ con più istanze, poi billing hour | elb / 2 |
| q-0579 | permissions boundary: intersezione con la policy | iam / 1 |
| q-0580 | bucket policy rifiutata: manca Principal | iam / 1 |
| q-0581 | SNS da subnet private: interface endpoint | conn / 1 |
| q-0582 | priorità clienti paganti: due code SQS | msg / 2 |
| q-0583 | richieste lunghe dietro ALB: SQS + Lambda, risultato in S3 | msg / 3 |
| q-0584 | 10–40 istanze su due AZ con la stessa cartella: EFS (Multi-Attach max 16, una AZ) | files / 2 |
| q-0585 | AD self-managed sul web server: AWS Managed Microsoft AD | iam / 1 |
| q-0586 | DynamoDB solo su rete AWS e solo una tabella: gateway endpoint + endpoint policy | conn / 1 |

Per dominio nel blocco: 5/4/2/2 (totale 180/147/146/113).

## 4. Ripasso (atlante)
- **Scheda "Tips & tricks d'esame"** in testa al Ripasso (statica in `index.html`, pulsante nella barra di salto): lettura della domanda, metodo dei tre giri collegato ai filtri della revisione (spec 012), consigli per il giorno dell'esame (in italiano), tabella *keyword → answer* (in inglese, come all'esame).
- **Schemi nuovi** in `diagrams.js`: tipi di volume EBS (primo schema dell'argomento `ebs`) e un secondo schema (`MORE`) per `s3` (tier di Intelligent-Tiering), `ddb` (chiave composta e GSI), `iam` (intersezione boundary/policy), `ec2` (placement groups).
- **Punti chiave** aggiunti in `topics.json` a s3, ddb, elb, msg, files, conn, iam, infra.

## 5. Criteri di accettazione
- [x] `validate.py` → OK, zero WARN.
- [x] `compare_bank.py main` → OK (13 aggiunte, 0 modificate).
- [x] `check_refs.py` → OK.
- [x] Smoke, migration, PWA, progress, exam e sync test → OK.
- [x] Schemi e scheda tips leggibili a 360 px nei temi chiaro e scuro, senza scroll orizzontale.
