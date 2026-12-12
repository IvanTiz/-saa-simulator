# Audit — simulatore vs exam guide ufficiale SAA-C03 (12/12/2026)

Fonte di riferimento: **solo la versione inglese** della exam guide (la traduzione `it_it` non è allineata, vedi in fondo).

- Guida: https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html
- Domini: `solutions-architect-associate-03-domain1.html` … `domain4.html`
- Technologies and concepts: `saa-technologies-concepts.html`
- Service mentions: `saa-service-mentions.html` (nomi brevi ufficiali dei servizi all'esame)
- In scope / out of scope: `saa-03-in-scope-services.html`, `saa-03-out-of-scope-services.html`

Metodo: script di parole chiave (regex, senza distinzione maiuscole/minuscole) su `public/bank.json` (724 domande), `public/learn.json` (lezioni, confronti, glossario, FAQ) e `public/cards.json`. "q+ans" = domande in cui il concetto compare nel testo della domanda o nella risposta giusta; "testo" = anche distrattori e spiegazione. È una misura approssimata: un conteggio basso indica dove guardare, non una prova di assenza.

## 1. Formato d'esame — conforme

| Voce | Guida | Simulatore |
|---|---|---|
| Domande | 65 (50 valutate + 15 non valutate, non riconoscibili) | 65 |
| Durata | non indicata nella guida (130 min dalla pagina dell'esame) | 130 min |
| Punteggio | scala 100–1.000, soglia 720, modello compensativo | stima 100–1.000, soglia 720 |
| Tipi di domanda | multiple choice (1 su 4); multiple response (≥ 2 giuste su ≥ 5) | 634 da 1/4, 85 da 2/5, 5 da 3/6 |
| Domini | 30 / 26 / 24 / 20 | 30,1 / 25,4 / 25,0 / 19,5 |

Nessuna azione sul formato.

## 2. Task statement — collegamento assente

Le domande hanno `domain` (1–4) ma non il task statement (14: 1.1–1.3, 2.1–2.2, 3.1–3.5, 4.1–4.4). Oggi non si può misurare né praticare la copertura per task: un dominio può essere "in peso" e avere un task quasi vuoto (per esempio 3.5 o 4.4).

## 3. Concetti dei task statement poco coperti (q+ans ≤ 3)

| Task | Concetto (dalla guida) | q+ans | testo | learn | carte |
|---|---|---|---|---|---|
| 1.1 | AWS shared responsibility model | 0 | 0 | 0 | 0 |
| 1.1 | Role-based access: AWS STS, role switching, cross-account | 2 | 11 | 8 | 3 |
| 1.1 | Permissions boundaries | 2 | 9 | 4 | 1 |
| 1.1 | ABAC (tag) | 1 | 1 | 1 | 0 |
| 1.2 | DDoS | 2 | 5 | 11 | 2 |
| 1.2 | SQL injection | 2 | 3 | 6 | 1 |
| 1.3 | Data classification | 3 | 12 | 16 | 1 |
| 1.3 | Renewing certificates | 2 | 3 | 8 | 1 |
| 2.1 | Horizontal vs vertical scaling | 3 | 6 | 3 | 0 |
| 2.1 | Publish/subscribe, fan-out | 1 | 4 | 18 | 0 |
| 2.2 | DR: pilot light | 1 | 2 | 9 | 1 |
| 2.2 | DR: warm standby | 2 | 3 | 9 | 1 |
| 2.2 | DR: active-active / multi-site | 1 | 2 | 6 | 2 |
| 2.2 | Immutable infrastructure | 3 | 3 | 7 | 0 |
| 2.2 | Proxy concepts (RDS Proxy) | 3 | 4 | 5 | 1 |
| 2.2 | Workload visibility (X-Ray) | 1 | 4 | 5 | 0 |
| 2.2 | Single points of failure | 2 | 9 | 1 | 0 |
| 3.2 | Lambda memory (resource size) | 2 | 3 | 0 | 0 |
| 3.2 | AWS Batch | 1 | 3 | 0 | 1 |
| 3.3 | Heterogeneous migrations (SCT) | 2 | 3 | 8 | 1 |
| 3.3 | Caching DynamoDB (DAX come risposta) | 2 | 20 | 15 | 2 |
| 4.1 | S3 Requester Pays | 1 | 4 | 0 | 0 |
| 4.1 | Multi-account (consolidated) billing | 1 | 2 | 4 | 0 |
| 4.1 | Storage auto scaling | 1 | 1 | 4 | 5 |
| 4.2 | EC2 hibernation | 2 | 3 | 1 | 1 |
| 4.2 | Gateway Load Balancer | 1 | 5 | 3 | 1 |
| 4.3 | Time series / columnar formats (costo) | 3 | 8 | 18 | 0 |
| 4.4 | NAT instance vs NAT gateway (costo) | 1 | 4 | 0 | 0 |
| 4.4 | NAT gateway condiviso vs uno per AZ | 3 | 5 | 1 | 0 |

Ben coperti (> 3, esempi): SCP 10, resource policies 23, VPC endpoints 18, NAT gateway 20, encryption in transit 25, key rotation 11, caching 29, RPO/RTO 8, failover 10, read replicas 6, data lake 9, streaming 22, lifecycle 21, Spot 10, DNS 31.

## 4. Servizi in scope con poca o nessuna presenza come risposta giusta

| Servizio (lista in scope inglese) | risposte giuste | testo | glossario | carte |
|---|---|---|---|---|
| AWS Auto Scaling (scaling plans) | 0 | 0 | – | – |
| Amazon Managed Grafana | 0 | 0 | – | – |
| AWS Proton | 0 | 0 | – | – |
| Amazon EKS Distro | 0 | 1 | – | – |
| AWS Health Dashboard | 0 | 2 | – | – |
| Amazon Translate | 0 | 3 | – | – |
| Amazon Polly (esempio nel task 2.2) | 0 | 4 | – | – |
| AWS CLI | 0 | 5 | – | – |
| Amazon SageMaker AI | 1 | 1 | – | – |
| AWS Firewall Manager | 1 | 1 | – | – |
| AWS Client VPN | 1 | 2 | – | – |
| Amazon Kinesis Video Streams | 1 | 2 | – | – |
| AWS License Manager | 1 | 1 | – | – |
| Amazon Detective | 1 | 4 | – | – |
| AWS Cost and Usage Report | 1 | 5 | – | – |
| AWS Artifact | 1 | 6 | – | – |
| Amazon Lex, Textract, Transcribe, Rekognition | 1 ciascuno | 3–5 | – | – |
| Amazon Comprehend (esempio nel task 2.2) | 2 | 7 | – | – |
| Amazon Managed Service for Prometheus | 1 | 2 | – | – |
| AWS Batch | 1 | 3 | – | sì |

Servizi in scope ma dismessi o chiusi ai nuovi clienti (lista `RETIRED` di `tools/validate.py`): AWS Data Pipeline, AWS Snow Family, AWS Application Discovery Service → mai come risposta (la guida non è aggiornata). AWS Proton e Amazon EKS Distro: stato da verificare sulla documentazione AWS prima di scriverci domande.

## 5. Nomi dei servizi

La guida ora elenca **Amazon Quick** (ex QuickSight) e **Amazon SageMaker AI**. Corretta il 12/12/2026 la nota in q-0200 e `topics.json` che diceva "la guida lo chiama ancora QuickSight". La banca usa già "Amazon Data Firehose" e "Managed Service for Apache Flink".

## 6. Differenze tra la guida inglese e la traduzione italiana (informativo)

| Categoria | Solo `it_it` | Solo inglese |
|---|---|---|
| Analytics | Amazon Data Firehose | AWS Data Pipeline |
| Management and Governance | AWS Trusted Advisor | AWS Proton |
| Media Services | Amazon Elastic Transcoder | – |
| Migration and Transfer | – | AWS Application Discovery Service |

Decisione: si usa sempre la versione inglese.

## 7. Misura di partenza (report di `validate.py`, 12/12/2026)

Con i criteri di `public/guide.json` (domanda + risposta giusta, rivisti rispetto allo script dell'audit):

- concetti alla soglia: **9/29**; sotto soglia: shared-responsibility 0/3, sts-cross-account 2/3, permissions-boundary 2/3, abac 1/3, sql-injection 2/3, cert-renewal 2/3, dr-pilot-light 1/3, dr-warm-standby 2/3, dr-multi-site 1/3, x-ray 1/3, lambda-memory 2/3, aws-batch 1/3, heterogeneous-migration 2/3, dax 2/3, requester-pays 1/3, consolidated-billing 1/3, storage-auto-scaling 0/3, hibernation 2/3, gwlb 1/3, nat-instance-vs-gateway 1/3;
- servizi in scope attivi usati da una risposta giusta: **106/112**; mai: Amazon EKS Distro, Amazon Polly, Amazon Translate, AWS CLI, AWS Health Dashboard, Amazon Managed Grafana;
- eccezioni (6): Data Pipeline, Snow Family, Application Discovery Service, VMware Cloud on AWS, Proton, AWS Auto Scaling (scaling plans);
- domande con task: 0/724.

## 8. Dopo la User Story 1 (12/12/2026)

40 domande nuove (`q-0925`–`q-0964`), invece delle ~46 previste: diversi concetti dell'elenco (fan-out SNS→SQS, filtri SNS, Step Functions, RDS Proxy, DDoS, AWS Artifact, formati colonnari) erano già coperti da 3–6 domande e altre domande sarebbero state doppioni. Ogni domanda nuova è stata confrontata con quelle esistenti sullo stesso concetto (stesso servizio giusto e scenario simile → scartata).

| Dominio | Prima | Nuove | Dopo | % |
|---|---|---|---|---|
| 1 | 218 | 10 | 228 | 29,8 |
| 2 | 184 | 12 | 196 | 25,7 |
| 3 | 181 | 6 | 187 | 24,5 |
| 4 | 141 | 12 | 153 | 20,0 |

- concetti alla soglia: **29/29** (erano 9/29);
- servizi in scope attivi usati da una risposta giusta: **112/112** (erano 106/112); Amazon EKS Distro scritto (q-0964), non serve l'eccezione;
- originalità: 0 casi su 40; `check_refs.py` OK (692 URL); giusta più lunga nel 28% delle domande;
- criteri rivisti in `guide.json`: `storage-auto-scaling` (anche "grows automatically"); servizio CUR (anche "Data Exports").

## 9. Task statement su ogni domanda (User Story 2)

Proposta con `tools/classify.py --tasks` (regole di `tools/tasks.py`: task predefinito per dominio × argomento + parole chiave della guida), poi revisione a mano: 88 casi incerti o senza predefinito letti uno per uno (23 corretti), più un controllo delle domande in 2.2 senza parole di disponibilità (20 spostate in 2.1) e in 1.2 senza parole di rete (10 spostate in 1.1/1.3). Sulle 40 domande nuove, assegnate a mano, le regole concordano in 34 casi su 40.

Distribuzione: 1.1 55 · 1.2 89 · 1.3 84 · 2.1 75 · 2.2 121 · 3.1 36 · 3.2 49 · 3.3 27 · 3.4 44 · 3.5 31 · 4.1 52 · 4.2 59 · 4.3 24 · 4.4 18. Ogni task ≥ 15 domande. Da ora `task` è obbligatorio e le soglie di copertura sono avvisi di `validate.py`.

## 10. Stato finale (12/12/2026)

- Banca: **764 domande** (228 / 196 / 187 / 153 → 29,8 / 25,7 / 24,5 / 20,0 %), tutte con `task`; ogni task ≥ 15 domande (minimo 4.4 con 18).
- Copertura della guida: **29/29** concetti al minimo, **112/112** servizi in scope attivi usati da una risposta giusta, 6 eccezioni motivate in `guide.json`.
- Glossario: **112 schede** (+20: servizi AI, Managed Grafana e Prometheus, AWS Health, Firewall Manager, Client VPN, Kinesis Video Streams, License Manager, Detective, Artifact, CUR, Batch, EKS Distro); flashcard: **148** (+20, `c-129`–`c-148`).
- App: filtro "Task della guida", sezione "Task della guida d'esame" con "Pratica su questo task", pratica mirata sul task più debole nel piano del giorno; `guide.json` offline (service worker `saa-v6`).
- Verifiche: `validate.py` OK senza avvisi; `compare_bank.py main` OK; `check_refs.py` OK; `lesson_stamp.py` 0 da rileggere; originalità 0 casi su 40; 14 test Playwright OK; prova manuale su viewport telefono: esame completo (65 domande 20/17/15/13, timer 130 min, revisione e consegna) e pratica sul task 3.5.
