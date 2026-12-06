# Spec 010 — Copertura completa della exam guide

| Voce | Valore |
|---|---|
| Stato | In corso — blocchi 1–3 completati, 467 domande (branch `feature/bank-growth-4`) |
| Data | 2026-12-06 |
| Backlog | SPEC.md §6, Fase 1 |
| Dipende da | spec 005 (metodo a blocchi), spec 006 (formato scenario), spec 007 (argomenti mancanti) |

## 1. Problema
Con 366 domande, ogni argomento ne ha almeno 10, ma confrontando le risposte giuste con i servizi e le competenze della exam guide SAA-C03 mancano ancora concetti d'esame: i servizi AI/ML gestiti (Textract, Comprehend e simili), alcuni database (DocumentDB, Keyspaces, MemoryDB), l'ingestione da SaaS (AppFlow), il DNS ibrido (Resolver endpoints), il chaos engineering (FIS, Resilience Hub) e diverse leve di costo. L'utente ha chiesto di arricchire la banca con tutte le domande utili per dominio, in autonomia.

## 2. Obiettivi
1. Una domanda per ogni concetto d'esame ancora scoperto, a blocchi di circa 34, finché i concetti utili non si esauriscono.
2. Distribuzione per dominio sempre vicina ai pesi d'esame (30/26/24/20%).
3. Stesse regole delle spec 005–007: formato scenario (50–90 parole), distrattori reali, R1–R4, `refs` verificati, regola dei 3 mesi, nessun servizio dismesso come risposta.

## 3. Non obiettivi
- Nessuna modifica all'app.
- Nessun nuovo argomento in `topics.json`: i servizi AI/ML vanno in `data`, come per le altre domande di analisi.

## 4. Metodo
Come la spec 005 §4. In più: prima di scrivere, ogni concetto viene cercato tra le risposte giuste e le opzioni della banca, per evitare duplicati. Ogni fatto viene cercato nel testo della pagina AWS, non solo nel titolo. Un concetto si scarta se la documentazione non lo conferma alla lettera o se è cambiato da meno di 3 mesi.

## 5. Blocchi
| Blocco | Domande | Contenuto (per dominio 1/2/3/4) | Stato |
|---|---|---|---|
| 1 | q-0367 – q-0400 (34) | 10/9/8/7 | completato |
| 2 | q-0401 – q-0434 (34) | 10/10/7/7 | completato |
| 3 | q-0435 – q-0467 (33) | 10/9/8/6 | completato |

## 6. Criteri di accettazione (per ogni blocco)
- [x] `validate.py` → OK, zero WARN, R3 nel 15–30%.
- [x] `compare_bank.py main` → OK (solo aggiunte e note nelle spiegazioni, nessuna risposta cambiata).
- [x] `check_refs.py` → OK.
- [x] Smoke, migration, PWA e progress test → OK.

## 7. Note di implementazione (blocco 1)
- 34 domande, tutte a risposta singola. Totale 400; per dominio 120/102/101/77.
- Concetti: Route 53 Resolver DNS Firewall, ABAC con tag, resource-based policy di Lambda, attesa per l'eliminazione delle chiavi KMS (7–30 giorni), IAM Roles Anywhere, remediation automatica di AWS Config, resource control policies (RCP), Object Lock in governance mode, DSSE-KMS, riferimenti a security group tra VPC in peering di Region diverse; Step Functions Distributed Map, AWS FIS (interruzione di corrente in una AZ), Resilience Hub, warm pool, DynamoDB Streams con Lambda, SNS FIFO con code SQS FIFO, RDS Proxy per failover più rapidi, S3 Batch Replication, ElastiCache Global Datastore; AppFlow, DocumentDB, Keyspaces, MemoryDB, io2 Multi-Attach, Textract, Comprehend, Lambda in un VPC con NAT gateway; strategia Spot price-capacity-optimized, recupero Bulk da Glacier, VPC peering contro Transit Gateway (costi), reserved capacity di DynamoDB, EFS Archive, EC2 Instance Savings Plans, pausa dei cluster Redshift.
- Al primo inserimento la quota R3 era salita al 28% (13 nuove domande su 34 con la giusta più lunga) e q-0394 violava R1: distrattori allungati senza cambiare le risposte, R3 al 26%.
- Scartati: health check di Route 53 per endpoint privati (funzionalità nuova, data di lancio non verificata) e classe di log Infrequent Access di CloudWatch Logs (rinominata Essentials: nome ambiguo rispetto all'esame).

## 8. Note di implementazione (blocco 2)
- 34 domande, tutte a risposta singola. Totale 434; per dominio 130/112/108/84 (30/26/25/19%); giusta più lunga nel 26%.
- Concetti: AWS Private CA, prefix list gestita di CloudFront nel security group dell'ALB, CloudFront VPC origins, autenticazione OIDC sull'ALB, aggregator di AWS Config, generazione di policy con IAM Access Analyzer, GuardDuty Malware Protection for S3, uso di chiavi KMS tra account, VPC Block Public Access, AWS WAF Bot Control; repliche dei segreti di Secrets Manager, zonal shift di ARC, EventBridge tra account, reserved concurrency di Lambda, predictive scaling, RDS blue/green, mount target EFS per AZ, Catch di Step Functions, broker Amazon MQ active/standby, NAT gateway regionale; Resolver inbound endpoint, Kinesis in modalità on-demand, storage effimero di Lambda fino a 10.240 MB, slow start dell'ALB, transazioni DynamoDB, Origin Shield, ElastiCache Serverless; Cost Optimization Hub, livelli archivio di S3 Intelligent-Tiering, cold storage di AWS Backup, NAT gateway per AZ contro i costi tra AZ, limiti di dati scansionati in Athena, oggetti sotto 128 KB non spostati dal lifecycle, HTTP API contro REST API.
- **Novità trovata durante la verifica:** i **NAT gateway regionali** (21 novembre 2025, più di 3 mesi prima dell'esame) si espandono da soli tra le AZ e non richiedono una subnet pubblica. Nessuna risposta esistente diventa sbagliata, perché le opzioni descrivono NAT gateway zonali; q-0014, q-0270, q-0357 e q-0393 ricevono una nota e il link alla documentazione (`updated` = 2026-12-06), q-0420 è una domanda nuova sul NAT gateway regionale. In `topics.json` la scheda `vpc` distingue NAT gateway zonali e regionali.

## 9. Note di implementazione (blocco 3)
- 33 domande, tutte a risposta singola. Totale 467; per dominio 140/121/116/90 (30/26/25/19%); giusta più lunga nel 25%.
- Concetti: custom key store CloudHSM, key material importato (BYOK), validazione DNS di ACM per il rinnovo automatico, Security Lake (OCSF), Audit Manager, CloudTrail Lake, Nitro Enclaves, periodo di rotazione KMS personalizzato (90–2.560 giorni), Shield Standard gratuito, chiave customer managed per DynamoDB; EventBridge Pipes, integrazione diretta API Gateway → SQS, health check calcolati di Route 53, replica dei backup automatici RDS in un'altra Region, redrive della dead-letter queue SQS, ribilanciamento delle AZ in Auto Scaling, copia dei backup tra Region con AWS Backup, target group pesati dell'ALB, dead-letter queue per le sottoscrizioni SNS; immagini container Lambda fino a 10 GB, Elastic Volumes, FSx for Lustre scratch, LSI solo alla creazione della tabella, concurrency scaling di Redshift, routing per path dell'ALB, IP statici dell'NLB, S3 Inventory; tag policy, vendita di Standard RI nel Reserved Instance Marketplace, overhead di 40 KB per oggetto in Glacier, deduplica di FSx for Windows, volumi sc1, Compute Optimizer per Lambda.
- Al primo inserimento q-0438 violava R1, la quota R3 era al 28% e q-0463 aveva meno di 50 parole: distrattori allungati e scenario ampliato, R3 al 25%.
- Scartati perché la documentazione non li confermava alla lettera: declarative policies per IMDSv2, condizione di bucket policy sulla chiave KMS, Direct Connect gateway multi-Region (la pagina ora consiglia un gateway per VPC), federated query di Athena, prezzi del flat-rate di CloudFront.
- Affermazioni corrette prima del commit: Intelligent-Tiering non monitora gli oggetti sotto 128 KB (non "costi di monitoraggio per oggetto"); le Standard RI non si scambiano, si modificano.
