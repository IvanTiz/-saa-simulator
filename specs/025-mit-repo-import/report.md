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

## Verifica dell'ambito (T015)

Fonti: exam guide SAA-C03, [In-scope AWS services](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-in-scope-services.html) e [Out-of-scope AWS services](https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-out-of-scope-services.html), lette il 12/12/2026 (entrambe le liste sono "non-exhaustive"); lista `RETIRED` di `tools/validate.py`.

| Concetto | Exam guide | `RETIRED` | Esito |
|---|---|---|---|
| AWS RAM (q-0901, q-0924) | in scope (Security, Identity, and Compliance) | no | tenuto |
| AWS Service Catalog (q-0902) | in scope (Management and Governance) | no | tenuto |
| STS AssumeRole (q-0903) | non elencato a parte: è parte di IAM, in scope | no | tenuto |
| ECS Anywhere (q-0904), EKS Anywhere (q-0905) | in scope (Containers) | no | tenuti |
| Serverless Application Repository (q-0906) | in scope (Compute) | no | tenuto |
| Amplify (q-0907), Device Farm (q-0908) | in scope (Front-End Web and Mobile) | no | tenuti |
| AppSync | non elencato | no | nessuna domanda nuova (già coperto); solo scheda del glossario |
| CloudTrail Insights e Lake, CloudWatch Logs (q-0909, q-0910) | in scope (CloudTrail, CloudWatch) | no | tenuti |
| X-Ray (q-0911) | in scope (Developer Tools) | no | tenuto |
| Systems Manager: State Manager, Run Command, Inventory (q-0912–q-0914) | in scope (Management and Governance) | no | tenuti |
| Strategie "7 Rs" (q-0915–q-0917) | concetto di migrazione (Application Migration Service in scope) | no | tenuti |
| AWS Data Exchange (q-0918) | in scope (Analytics) | no | tenuto |
| AppFlow, Keyspaces, Neptune, Outposts, Wavelength, Elastic Beanstalk | in scope | no | già coperti dalla banca, nessuna domanda nuova |
| Timestream | non elencato | `Timestream for LiveAnalytics` | nessuna domanda nuova; solo scheda (InfluxDB) |
| Lightsail | **out of scope** (Compute) | no | scartato come risposta; resta solo come distrattore |
| VMware Cloud on AWS | in scope (Compute) | no | scartato come risposta corretta: dal 2024 lo vende Broadcom, non AWS. La exam guide non è aggiornata: elenca ancora anche Data Pipeline e Snow Family, che sono in `RETIRED` |
| Migration Hub, Application Discovery Service | Migration Hub non elencato; Discovery in scope | sì | esclusi (chiusi ai nuovi clienti) |

Nessuna risposta corretta del blocco q-0901–q-0924 usa un servizio out of scope. CodeArtifact (q-0906) e CodeDeploy (q-0907) compaiono solo come distrattori: sono out of scope, ma qui servono solo da alternativa sbagliata e restano plausibili.

Pesi dei domini dopo il blocco: 30,1 / 25,4 / 25,0 / 19,5 (obiettivo 30/26/24/20 ± 2). Schede del glossario aggiunte: amplify, appflow, data-exchange, device-farm, keyspaces, ram, service-catalog, wavelength, x-ray, appsync, elastic-beanstalk, serverless-application-repository, timestream (91 in totale).

## Flashcard, schemi, pattern, laboratori

| Tipo | Esaminati | Importati | Scartati (motivo) |
|---|---|---|---|
| Flashcard (`FLASHCARDS.md`) | ~146 sezioni di riepilogo, 11 trucchi mnemonici (R4) | 0 | tutte: il 12/12/2026 l'utente ha chiesto di togliere la funzione Flashcard dall'app (T026 annullato) |
| Diagrammi Mermaid | 13 aree (R5) | 6 schemi ridisegnati: `files`, `mon`, `iac`, `cont`, `cost` e un secondo schema `ebs` (snapshot e copia) | le altre aree avevano già uno schema nell'atlante; i dettagli dei Mermaid non verificati sulla doc non sono stati ripresi |
| Master sheet dei pattern | ~200 righe in 22 gruppi (R6) | 49 pattern (`p-001`–`p-049`) in 6 gruppi, con fonti dalle schede del glossario | righe duplicate di confronti o schede già presenti, o troppo di dettaglio per un pattern d'esame |
| Playbook interattivi | 14 (R8) | 9 laboratori (`iam`, `sgnacl`, `cidr`, `dr`, `alarm`, `buy`, `transfer`, `athena`, `kinesis`), 41 casi di prova con fonte AWS | gli altri playbook non sono stati rifatti: R8 ha scelto i 9 con le regole d'esame più frequenti |
| STUDY-ROADMAP | percorsi, routine, checklist, prontezza 85% (R7) | percorso dai giorni rimasti, piano in 3 fasce, checklist pre-esame `saa_check`, obiettivo 85% | gli hands-on lab (l'utente non ha un account AWS); le note "fast learn" (ridondanti con lezioni e glossario) |
| `exam-reviews/`, PDF della exam guide nel repository | — | 0 | log personali senza valore di studio; si usa la guida ufficiale online |

## Verifiche dei fatti

- Laboratori: regole confermate il 12/12/2026 sulle pagine inglesi (IAM evaluation logic anche cross-account, NACL e porte effimere 1024-65535, CIDR /16–/28 e 5 indirizzi riservati, allarmi M su N e dati mancanti, Savings Plans "up to 72%", Spot "up to 90%", Athena 10 MB minimo per query, shard Kinesis 1 MB/s o 1.000 record/s in scrittura e 2 MB/s in lettura, AWS Data Transfer Terminal solo per clienti Enterprise Support).
- La pagina del whitepaper DR non dà soglie numeriche di RPO/RTO per strategia: il laboratorio DR usa le descrizioni qualitative (ore, decine di minuti, minuti, quasi zero) e non numeri inventati.
- Il prezzo di Athena (5 USD per TB) è l'esempio della pagina prezzi, senza Region: nel laboratorio è un parametro modificabile.

## Copertura del report (SC-005)

Tutti i tipi di contenuto esaminati hanno una riga con esito e motivo: domande (298), concetti scoperti (30), flashcard, diagrammi, pattern, playbook, roadmap, log ed esclusioni.
