# Report — Spec 025: integrazione del repository open SAA-C03 (MIT)

Fonte: `ChathurangaVKD/AWS-Certified-Solutions-Architect-Associate-SAA-C03`, commit `85e7e15`. Ogni riga rende conto di cosa è stato esaminato, importato (riscritto) o scartato e perché.

## Domande (298 del simulatore del repository)

| Esito | Numero | Note |
|---|---|---|
| Esaminate | 298 | confronto dei termini nelle risposte giuste con il testo della banca |
| Concetti già coperti dalla banca | la maggior parte | nessuna importazione |
| Concetti scoperti (R3) | 30 | vedi tabella sotto |
| Domande nuove scritte | 19 | `q-0901`–`q-0918`, `q-0924` |
| Domande scritte e poi tolte (doppioni) | 5 | `q-0919`–`q-0923`: id bruciati, mai riusati |

## Concetti scoperti

| Concetto | Area | Esito | Domande |
|---|---|---|---|
| VPC sharing con AWS RAM (riduzione dei costi) | Governance | nuova | q-0901 |
| Transit gateway condiviso con AWS RAM | Governance | nuova | q-0924 |
| AWS Service Catalog | Governance | nuova | q-0902 |
| STS AssumeRole tra account per un'automazione | Governance | nuova (meccanismo già in q-0587, scenario diverso) | q-0903 |
| ECS Anywhere | Compute ibrido | nuova | q-0904 |
| EKS Anywhere | Compute ibrido | nuova | q-0905 |
| Serverless Application Repository | Compute ibrido | nuova | q-0906 |
| VMware Cloud on AWS | Compute ibrido | scartato: dal 2024 lo vende Broadcom, non più AWS | — |
| Lightsail | Compute ibrido | non scritto: già presente nella banca come distrattore | — |
| Amplify Hosting | Front-end e mobile | nuova | q-0907 |
| Device Farm | Front-end e mobile | nuova | q-0908 |
| AppSync | Front-end e mobile | già coperto (q-0520, q-0679); aggiunta la scheda del glossario | — |
| CloudTrail Insights | Monitoraggio | nuova | q-0909 |
| CloudWatch Logs subscription filters | Monitoraggio | nuova | q-0910 |
| X-Ray | Monitoraggio | nuova | q-0911 |
| CloudTrail Lake | Monitoraggio | già coperto (3 presenze) | — |
| State Manager | Systems Manager | nuova | q-0912 |
| Run Command | Systems Manager | nuova | q-0913 |
| Inventory + resource data sync | Systems Manager | nuova | q-0914 |
| Replatform | Migrazione | nuova | q-0915 |
| Repurchase | Migrazione | nuova | q-0916 |
| Retire / Retain | Migrazione | nuova | q-0917 |
| Rehost / Refactor / Relocate | Migrazione | già coperti (6, 5 e 1 presenze) | — |
| AWS Data Exchange | Dati | nuova | q-0918 |
| AppFlow | Dati | doppione di q-0386, tolta | (q-0919) |
| Keyspaces | Dati | doppione di q-0388, tolta | (q-0920) |
| Neptune | Dati | doppione di q-0187, tolta | (q-0921) |
| Timestream | Dati | già coperto (q-0188, Timestream for InfluxDB; LiveAnalytics chiuso ai nuovi clienti dal 20/06/2025); aggiunta la scheda | — |
| Outposts | Edge e ibrido | doppione di q-0129, tolta | (q-0922) |
| Wavelength | Edge e ibrido | doppione di q-0263, tolta | (q-0923) |
| Elastic Beanstalk | Edge e ibrido | già coperto (q-0213 e la domanda sulle deployment policy); aggiunta la scheda | — |

Pesi dei domini dopo il blocco: 30,1 / 25,4 / 25,0 / 19,5 (obiettivo 30/26/24/20 ± 2). Schede del glossario aggiunte: amplify, appflow, data-exchange, device-farm, keyspaces, ram, service-catalog, wavelength, x-ray, appsync, elastic-beanstalk, serverless-application-repository, timestream (91 in totale).

## Flashcard, schemi, pattern, laboratori

| Tipo | Esaminati | Importati | Scartati (motivo) |
|---|---|---|---|
