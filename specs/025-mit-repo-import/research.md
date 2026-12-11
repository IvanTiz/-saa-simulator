# Research — Spec 025 Integrazione del repository open SAA-C03 (MIT)

Fonte: `ChathurangaVKD/AWS-Certified-Solutions-Architect-Associate-SAA-C03`, commit **`85e7e15`** (2026-12-07), licenza MIT, "Copyright (c) 2025 AWS Solution Architect Study Guide Contributors". Analisi del 2026-12-11; testi scaricati solo nello scratchpad.

## R1. Licenza, provenienza e crediti

- **Decision**: `CREDITS.md` nella radice (testo MIT completo, link, commit `85e7e15`, elenco di cosa è derivato) e una copia pubblica `public/credits.txt` (il sito pubblica solo `public/`, vedi workflow Pages); link "Crediti e licenze" in fondo alla home. Ogni elemento derivato ha il campo `origin: "mit-saa-c03"`; l'app mostra "Adattata da: repository open SAA-C03 (MIT)" accanto alle fonti.
- **Rationale**: la MIT richiede di includere avviso di copyright e licenza "in all copies or substantial portions"; la copia in `public/` accompagna il sito pubblicato.
- **Alternatives considered**: solo link nel README (non accompagna il sito); nota per ogni elemento con il testo della licenza (ridondante).

## R2. Originalità del repository

- Controllo: 0 sequenze di 10 parole in comune con i set Tutorials Dojo locali su 9 file campione e sulle 298 domande del simulatore (59.265 sequenze). La `CONTENT-POLICY.md` dichiara solo contenuti originali.
- **Decision**: accettare il repository come fonte MIT; escludere `exam-reviews/` (log personali, origine dei test non verificabile) e il PDF della exam guide incluso.

## R3. Domande: concetti scoperti

Le 298 domande (13 aree, mediana 23 parole, 7 a risposta multipla) sono in forma strutturata in `simulator/questions.js`. Confronto dei termini nelle risposte giuste con tutto il testo della banca: 68 termini mai presenti; tolti formulazioni diverse e servizi ritirati (QLDB, Pinpoint, Kinesis Data Analytics, Migration Hub, Application Discovery Service, App Mesh), restano i concetti scoperti:

| Area | Concetti (presenze nelle risposte della banca) |
|---|---|
| Governance | AWS RAM resource sharing (1), Service Catalog (0), STS AssumeRole/temporary credentials (1) |
| Compute ibrido | VMware Cloud on AWS (0), ECS Anywhere / EKS Anywhere (0), Lightsail (0), Serverless Application Repository (0) |
| Front-end e mobile | Amplify (0), Device Farm (0), AppSync (1) |
| Monitoraggio | CloudTrail Insights (0), CloudWatch Logs subscription filters (0), X-Ray (0), CloudTrail Lake (1) |
| Systems Manager | State Manager (0), Run Command (0), Inventory (0) |
| Migrazione | strategie "7 Rs" (rehost, replatform, refactor, repurchase, retire, retain, relocate) (0) |
| Dati | AWS Data Exchange (0), AppFlow (1), Keyspaces (1), Timestream (1), Neptune (1) |
| Edge e ibrido | Outposts (1), Wavelength (1), Elastic Beanstalk (1) |

- **Decision**: blocco di **~30 domande nuove** (1–2 per concetto, in stile d'esame con scenario, opzioni bilanciate, mini-lezione), id da un **blocco riservato `q-0901`–`q-0999`** per non collidere con la spec 024 (che parte da `q-0627` su un altro branch). Prima di scrivere ogni concetto si verifica che il servizio sia nella lista "in scope" della exam guide SAA-C03 e non sia chiuso ai nuovi clienti.
- **Rationale**: valore aggiunto = solo concetti assenti; il blocco riservato rispetta "id mai cambiati" senza rinumerare al merge.
- **Alternatives considered**: importare tutte le 298 domande riscritte (duplicherebbero la banca); partire da `q-0627` e rinumerare al merge (rischioso se una delle due spec viene pubblicata prima).

## R4. Flashcard

- Il `FLASHCARDS.md` del repository non è fatto di carte domanda/risposta: sono 146 sezioni di riepilogo con **11 trucchi mnemonici** ("Deny Always Wins", "Multi-AZ = Availability, Read Replicas = Reads"…).
- **Decision**: carte nuove = (a) una carta per ciascun concetto scoperto di R3 (requisito → servizio) e (b) le mnemoniche utili come carte "Come ricordarlo" verificate (fronte: la confusione, retro: la regola + la mnemonica in inglese). Obiettivo ~30 carte, id dal prossimo libero (`c-129`…), `origin`.
- **Rationale**: le carte esistenti (128) coprono già i confronti principali; le mnemoniche aggiungono un aiuto alla memoria che oggi manca.

## R5. Schemi per i 6 argomenti senza schema

- **Decision**: schemi SVG in `public/diagrams.js` (`DG`) per `ebs`, `files`, `mon`, `iac`, `cont`, `cost`, nello stile esistente (classi `.dg`), ispirati ai Mermaid del repository ma con fatti verificati:
  - `ebs`: EC2 + volumi EBS nella stessa AZ, snapshot in S3, copia in un'altra AZ/Region, instance store effimero.
  - `files`: EFS (NFS, multi-AZ), FSx for Windows (SMB + AD), FSx for Lustre (↔ S3), S3 File Gateway e DataSync dal data center.
  - `mon`: risorse → CloudWatch (metriche, log, allarmi) · API → CloudTrail · configurazione → Config · rete → Flow Logs · azioni con EventBridge/SNS.
  - `iac`: template → stack → risorse; change set; drift; StackSets in più account/Region.
  - `cont`: ECR → ECS/EKS → Fargate o EC2, ALB davanti al servizio.
  - `cost`: Cost Explorer (analisi), Budgets (avvisi/azioni), tag, Compute Optimizer, opzioni d'acquisto.
- Le lezioni di questi argomenti ricevono `how` (ora obbligatorio, `learn_check.py`), didascalia con la provenienza.
- **Rationale**: nessuna libreria (Mermaid richiederebbe una dipendenza esterna e la rete), offline, stile coerente.

## R6. Pattern d'esame

- Il master sheet ha ~200 righe numerate "requisito → servizio" in 22 gruppi (security, compute, storage, networking, database, ML, Multi-AZ, DR, decoupling, caching, costi…).
- **Decision**: nuova sezione `patterns` in `learn.json` con **≥ 40 pattern** scelti tra i più frequenti all'esame (uno per requisito distinto, niente duplicati con i confronti): `req` (EN), `arch` (EN), `svc` (chiavi glossario o `text:`), `trap` (IT), `cmp`, `refs`, `origin`, `group`. Mostrati come quarta sotto-scheda del glossario ("Pattern") e inclusi nell'export Markdown; collegati dall'atlante.
- **Rationale**: il glossario è "sempre disponibile" (spec 023) ed esportabile: luogo naturale.

## R7. Metodo di studio nel pannello di prontezza

- Codice esistente: `ready()` in `app.js` (data, 4 obiettivi `READY`, piano del giorno con 3 voci, modalità finale negli ultimi 3 giorni).
- **Decision**:
  - **Percorso** dai giorni rimasti: > 28 completo · 7–28 fast · 2–6 ultra-fast · 1 ripasso leggero · 0 giorno d'esame.
  - **Piano del giorno** in 3 fasce (mattina / pomeriggio / sera) con azioni-pulsante che aprono una modalità: lezione dell'argomento più debole + pratica mirata (mattina), laboratorio o pratica per tipo config se disponibile (pomeriggio), flashcard + ripassa errori + glossario (sera); esame/Sprint secondo il percorso (completo: esame ogni 3 giorni; fast: esame ogni 2 giorni + Sprint; ultra-fast: Sprint al giorno, esame se manca da > 2 giorni). Quantità di domande dal calcolo attuale (`tgt`).
  - **Checklist** per periodo (14–8 giorni: "2 settimane prima"; 7–2: "1 settimana prima"; 1: "giorno prima"; 0: "giorno dell'esame") con voci adattate all'app e all'esame online; stato in una nuova chiave `saa_check` `{voce: true}` aggiunta a `PDEF` e a `parseProg()` (file senza `saa_check` resta valido, `format` invariato come per `saa_cards`).
  - **Obiettivo 85%**: media della percentuale di giuste nelle ultime 3 simulazioni complete o Sprint (`saa_hist` ha `c`/`n`) ≥ 85%; si aggiunge agli obiettivi esistenti.
- **Rationale**: riusa il pannello che l'utente apre ogni giorno; la checklist è un dato utente da spostare tra dispositivi.

## R8. Laboratori

- **Decision**: modulo `public/labs.js` con **funzioni pure** (testabili in Node) + rendering; nuova sezione "Laboratori" nell'atlante (voce nella barra di salto) e pulsante "Laboratorio" nelle schede degli argomenti collegati; nascosti durante esame/Sprint in corso. 9 laboratori:

| Id | Laboratorio | Regola (fonte AWS) |
|---|---|---|
| `iam` | Valutazione richiesta | deny esplicito → SCP → resource/identity allow → boundary/session → deny implicito (IAM policy evaluation logic) |
| `sgnacl` | Pacchetto SG/NACL | SG stateful solo allow; NACL stateless, regole in ordine, porte effimere 1024–65535 |
| `cidr` | CIDR e sovrapposizioni | dimensioni /16–/28, 5 indirizzi riservati per subnet, sovrapposizione blocca peering/TGW routing |
| `dr` | Strategia DR | RPO/RTO e budget → backup & restore / pilot light / warm standby / multi-site (DR whitepaper) |
| `alarm` | Allarme M-of-N | datapoints to alarm M su N periodi, stato ALARM/OK/INSUFFICIENT_DATA |
| `buy` | Mix d'acquisto EC2 | sconti "fino a" (SP/RI fino al 72%, Spot fino al 90%) come parametri modificabili, costo risultante |
| `transfer` | Rete o trasferimento fisico | giorni = TB × 8 × 10⁶ / (Mbps × utilizzo × 86.400); Snowball mai consigliato (chiuso ai nuovi clienti), alternativa citata: Data Transfer Terminal |
| `athena` | Costo Athena | prezzo per TB scansionato (parametro con valore indicato e data/Region), minimo 10 MB per query, effetto di compressione/colonnare/partizioni |
| `kinesis` | Shard Kinesis (provisioned) | per shard: scrittura 1 MB/s o 1.000 record/s, lettura 2 MB/s condivisa (o enhanced fan-out per consumer) |

- Ogni laboratorio: casi di prova in `tests/lab_cases.json` con fonte AWS; eseguiti da `tests/labs_unit.mjs` (Node) e un caso per laboratorio anche nel test Playwright.
- **Rationale**: logica separata e verificabile; nessuna libreria; prezzi come parametri per non invecchiare.

## R9. Rapporto con la spec 024

- Le due spec sono su branch separati da main. Le domande della 025 usano `q-0901`+ (R3). Se la 024 arriva su main prima, al merge le domande della 025 ricevono `kind`/`qual` (la validazione lo chiederà); se arriva dopo, la 024 le classificherà con le altre.
