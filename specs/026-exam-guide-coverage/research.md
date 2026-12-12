# Research — Spec 026: copertura della exam guide SAA-C03

Fonti: solo la versione **inglese** della guida e della documentazione AWS (decisione dell'utente, 12/12/2026). Dati dell'audit in [audit.md](audit.md).

## R1. Dove vive l'elenco della guida (task, concetti, servizi)

- **Decision**: un file unico **`public/guide.json`** con `source` (URL inglese), `read` (data di lettura), `tasks` (14, con dominio e titolo ufficiale), `concepts` (concetti controllabili con criterio di riconoscimento e soglia), `services` (lista in scope con stato ed eventuale motivo di eccezione). Lo leggono `tools/validate.py` (controlli e report) e l'app (titoli dei task per la pratica e il pannello).
- **Rationale**: FR-009 chiede un solo punto aggiornabile; l'app ha bisogno dei titoli dei task, gli strumenti di tutto il resto. Un JSON in `public/` serve a entrambi senza duplicare i 14 titoli tra Python e JavaScript.
- **Alternatives considered**: costante in `tools/guide.py` più una copia dei titoli in `app.js` (due punti da tenere allineati); campo dentro `topics.json` (mescola atlante e guida).
- **Conseguenza**: `guide.json` entra in `SHELL` di `sw.js` (uso offline) e `VERSION` passa a `saa-v6`.

## R2. Assegnare il task alle 724 domande esistenti

- Matrice dominio × argomento (audit): l'argomento indica quasi sempre il task dentro il dominio.
  - D1: `iam` → 1.1; `sec`, `vpc`, `sgnacl`, `conn`, `edge`, `elb` → 1.2; `s3`, `mon`, `db`, `ddb`, `files`, `ebs`, `data` → 1.3 (protezione e governance dei dati), con parole chiave che spostano a 1.1 (account, SCP, federation, role) o 1.2.
  - D2: `dr` → 2.2; `msg`, `cont` → 2.1; per gli altri decide il testo: availability, failover, Multi-AZ, disaster, RPO/RTO, backup, durability → 2.2, altrimenti 2.1.
  - D3: `s3`, `ebs`, `files` → 3.1; `ec2`, `cont`, `msg` → 3.2; `db`, `ddb` → 3.3; `vpc`, `conn`, `edge`, `elb`, `infra` → 3.4; `data` → 3.5.
  - D4: `s3`, `files`, `ebs` → 4.1; `ec2`, `cont`, `elb` → 4.2; `db`, `ddb` → 4.3; `vpc`, `conn`, `edge` → 4.4; `cost`, `wa`, `data`, `msg`, `mon` → dal testo (storage, compute, database, rete).
- **Decision**: regole in **`tools/tasks.py`** (default per dominio e argomento più parole chiave), proposta con `tools/classify.py --tasks`, revisione a mano dei casi ambigui (stimati sotto il 20%), poi il valore è scritto in `bank.json` e la validazione controlla solo la coerenza con il dominio (non ripropone).
- **Rationale**: stesso metodo di `kind`/`qual` (spec 024): le regole propongono, la persona decide; ripetibile per le domande future.
- **Alternatives considered**: assegnazione tutta a mano (724 domande, lenta); solo regole senza revisione (errori silenziosi).

## R3. Report di copertura

- **Decision**: in `validate.py`, dopo i controlli esistenti:
  - errore: `task` mancante, non nell'elenco o di un altro dominio;
  - avviso: task con meno di **15** domande; concetto con meno di **3** domande (criterio sul testo della domanda e sulla risposta giusta, senza distinguere maiuscole e minuscole); servizio con stato `active` senza alcuna risposta giusta;
  - informazione: una riga per task con il numero di domande.
- I criteri dei concetti sono quelli dello script dell'audit, rivisti; un falso positivo o negativo si corregge nel criterio.
- **Rationale**: le soglie diventano un controllo permanente come le altre regole della banca.

## R4. Stato dei servizi della tabella 4 (verificato il 12/12/2026, pagine inglesi)

| Servizio | Stato | Fonte |
|---|---|---|
| AWS Proton | **fine del supporto il 7/10/2026**, iscrizioni chiuse dal 7/10/2025 → eccezione, aggiunto a `RETIRED` | docs.aws.amazon.com/proton/latest/userguide/proton-end-of-support.html |
| AWS Auto Scaling (scaling plans) | disponibile, ma AWS pubblica una guida per migrare alle policy di EC2 Auto Scaling e Application Auto Scaling → **eccezione** (non consigliarlo come risposta); resta nel glossario come "confuso con" EC2 Auto Scaling | docs.aws.amazon.com/autoscaling/plans/userguide/migrate-scaling-plan.html |
| Amazon EKS Distro | attivo (release del 08/12/2026) | distro.eks.amazonaws.com |
| Managed Grafana, Managed Prometheus, Health Dashboard, Polly, Translate, Firewall Manager, Client VPN, Kinesis Video Streams, License Manager, Artifact | attivi, nessun avviso | pagine "What is" delle rispettive guide |
| Amazon Detective | attivo (analisi della causa dei finding con behavior graph da CloudTrail, VPC Flow Logs e finding di GuardDuty; nessun avviso) — verificato in T005 | docs.aws.amazon.com/detective/latest/userguide/what-is-detective.html |
| AWS Cost and Usage Report | attivo; **CUR 2.0 in AWS Data Exports** è "the new and recommended way"; consegna in S3, query con Athena (Parquet) → le domande nuove dicono "CUR 2.0 export in AWS Data Exports" — verificato in T005 | docs.aws.amazon.com/cur/latest/userguide/what-is-data-exports.html |
| AWS Data Pipeline, AWS Snow Family, Application Discovery Service, VMware Cloud on AWS | eccezioni già note (`RETIRED`, spec 025) | — |

## R5. Blocco di domande nuove

- **Decision**: circa **46 domande** da `q-0925`, scelte per colmare i deficit (ogni concetto a 3, ogni servizio attivo a 1) e riportare i domini verso 30/26/24/20 sul totale di ~770:

| Dominio | Ora | Nuove | Dopo | % |
|---|---|---|---|---|
| 1 | 218 | 13 | 231 | 30,0 |
| 2 | 184 | 16 | 200 | 26,0 |
| 3 | 181 | 4 | 185 | 24,0 |
| 4 | 141 | 13 | 154 | 20,0 |

- Ripartizione indicativa (deficit fino a 3 domande):
  - **D1 (13)**: shared responsibility model ×3 (1.1), permissions boundary, ABAC ×2, STS/role switching cross-account (1.1); DDoS con Shield Advanced, SQL injection con WAF (1.2); rinnovo certificati ACM, AWS Artifact per report di conformità, AWS CLI con MFA (1.3/1.1).
  - **D2 (16)**: SNS→SQS fan-out ×2, Step Functions/event-driven (2.1); pilot light ×2, warm standby, multi-site active-active ×2, X-Ray ×2, single point of failure, Polly, Translate o Comprehend (servizi gestiti del task 2.2), Health Dashboard, Managed Grafana (2.2).
  - **D3 (4)**: memoria Lambda, AWS Batch, DAX, migrazione eterogenea con DMS + SCT (3.2/3.3); EKS Distro solo se scrivibile in modo plausibile, altrimenti eccezione motivata.
  - **D4 (13)**: Requester Pays ×2, storage auto scaling (RDS) ×2 (4.1/4.3); consolidated billing ×2, EC2 hibernation, Gateway Load Balancer ×2 (4.2); NAT instance vs NAT gateway ×2, NAT condiviso vs uno per AZ (4.4); formato colonnare/time series (4.3).
- Concetti già a 3 (classificazione dati, scaling orizzontale/verticale, immutable infrastructure, RDS Proxy, NAT per AZ, time series): una domanda solo se serve ai pesi.
- Regole di scrittura: `docs/QUESTION-GUIDE.md` (R1–R4), `kind`/`qual`, mini-lezione obbligatoria, `originality.py`, `check_refs.py`, nomi brevi ufficiali dalla pagina "service mentions".

## R6. Pratica e prontezza per task nell'app

- Codice esistente: la pratica filtra per dominio (`pDom`), argomento (`pTop`) e tipo (`pKind`) in `startPrac()`; le statistiche per tipo si calcolano da `saa_q` (`{id: {n, c, …}}`) in `stats()`; il pannello "Pronto all'esame?" è `ready()`.
- **Decision**:
  - quarto filtro **`pTask`** ("Tutti i task" + 14 voci "2.2 · Design highly available…"); scegliendo un task il dominio si allinea; `startPrac()` filtra anche per `task`;
  - nel pannello "Pronto all'esame?" una sezione **"Task della guida"**: per ogni task con almeno 5 risposte, percentuale di giuste e domande viste; il task più debole (≥ 10 risposte, sotto il 70%) ha il pulsante "Pratica su questo task" (`data-task`), che il piano del giorno può proporre;
  - nessuna chiave nuova in `localStorage`: tutto da `saa_q` e da `task` della domanda (FR-012).
- **Rationale**: riuso dei pattern della spec 024; dati utente invariati, quindi esporta/importa e gist non cambiano.

## R7. Nomi dei servizi

- La guida ora usa **Amazon Quick** (ex QuickSight, corretta la nota il 12/12/2026) e **Amazon SageMaker AI**. Le domande nuove usano i nomi brevi ufficiali; le esistenti con "QuickSight" restano valide (nome storico ancora riconoscibile), con la nota nella spiegazione dove già c'è.
