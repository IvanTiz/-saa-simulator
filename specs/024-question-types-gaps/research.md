# Research — Spec 024 Tipi di domanda e domande sulle lacune

Analisi fatta il 2026-12-11 sul computer dell'utente (testo dei set estratto solo nello scratchpad della sessione, mai nel repository). Qui solo numeri aggregati e nomi di concetti.

## R1. Profilo dei set Tutorials Dojo (TD) e della banca

| Misura | Set TD (479) | Banca (626) |
|---|---|---|
| Risposta singola / scegli 2 / scegli 3 | 85,8% / 13,8% / 0,4% | 90,9% / 9,1% / 0% |
| Domini (TD senza il set bonus) | Secure 31% · Resilient 27% · High-Perf. 31% · Cost 11% | 30 / 26 / 24 / 20% |
| Parole per domanda (testo + opzioni) | mediana 151 | media 93 |
| Domande con "correct answer is/are" leggibile | 384 | — |

Tipi di ragionamento, classificati con le stesse regole per le due fonti (euristica, da usare solo come ordine di grandezza):

| Tipo | TD | Banca |
|---|---|---|
| Scelta del servizio | 39% | 53% |
| Troubleshooting | 18% | 20% |
| Architettura con qualificatore | 15% | 9% |
| Migrazione e ibrido | 15% | 8% |
| Lettura di policy e configurazioni | 11% | 4% |
| Concetto e principio | 3% | 6% |

- **Decision**: obiettivi di calibrazione (minimo di SC-005 = metà della quota TD, arrotondato): configurazioni ≥ 6%, migrazione/ibrido ≥ 10%, qualificatore ≥ 10%, scegli 2 + scegli 3 ≥ 12% con almeno 5 "Choose three"; domini invariati (30/26/24/20 ± 2) perché il riferimento è la guida d'esame, non i set TD (che hanno pochissime domande Cost).
- **Rationale**: i set TD sono un campione di stile; i pesi ufficiali restano quelli della exam guide.

## R2. Lacune per servizio e concetto

Metodo: per ogni servizio o funzionalità (glossario della spec 023 + lista di candidati) quota di risposte giuste che lo citano nei set TD e nella banca; lacuna se la banca ha meno della metà della quota TD (i rapporti sono gonfiati perché le risposte TD sono più lunghe, quindi conta l'ordine). A livello di singoli termini la banca copre quasi tutto (gli n-grammi mancanti sono rumore o nomi lunghi al posto delle sigle).

- **Decision — lacune ad alta priorità (blocco 1)**:
  1. **Migrazione e ibrido**: DMS (+ Schema Conversion), DataSync, Storage Gateway (File, Volume, Tape), Transfer Family, AWS Data Transfer Terminal (GA dicembre 2024), Application Migration Service, Direct Connect + VPN.
  2. **Compute e scaling**: politiche di EC2 Auto Scaling (target tracking, step, scheduled, predictive, warm pools, lifecycle hooks), funzioni dell'ALB (path/host routing, autenticazione, pesi, sticky), placement group, Elastic Network Adapter / EFA.
  3. **Container**: ECS (task role, capacity provider, service auto scaling), EKS (Fargate profile, Cluster Autoscaler/Karpenter), ECR.
  4. **Monitoraggio**: CloudWatch alarm, agent, Logs, metric filter, EventBridge rule (ex CloudWatch Events), Config remediation.
  5. **Database**: Aurora (custom endpoint, Replicas, Serverless v2, Global Database), read replica vs Multi-AZ, IAM DB authentication, ElastiCache AUTH/cluster mode.
  6. **Storage file**: FSx for Windows, FSx for NetApp ONTAP, FSx for Lustre; S3 multipart upload, Object Lock, MFA Delete.
  7. **Sicurezza di rete**: AWS Network Firewall, WAF, Directory Service.
  8. **Analytics**: Kinesis Data Streams, Glue, Lake Formation, Redshift, EMR.
  9. **Altro**: AppSync, Elastic Beanstalk, CloudFront `Cache-Control`/TTL.
- **Rationale**: incroci tra quota di risposte TD e tipo "migrazione/ibrido" sotto-rappresentato.
- **Alternatives considered**: usare tutti i termini mancanti (rumore, nomi lunghi); prendere i set TD come elenco di domande da "rifare" (vietato: copyright).

## R3. Esempi pubblici AWS

- La exam guide SAA-C03 (docs.aws.amazon.com) **non** contiene domande d'esempio; conferma però i formati: *multiple choice* (1 giusta su 4) e *multiple response* ("two or more correct responses out of five or more response options").
- Il PDF con le domande d'esempio (d1.awsstatic.com) e la pagina della certificazione non sono raggiungibili da questa sessione (permessi di rete).
- **Decision**: per formati e pesi vale la exam guide; per i tipi di domanda "AWS" si usa la Official Study Guide (R3b).

### R3b. AWS Certified Solutions Architect Official Study Guide (fornita dall'utente)
- File `AWS Certified Solutions Architect Official Study Guide.pdf` (radice del progetto, non versionato): **prima edizione 2017** (Wiley/AWS), scritta per l'esame **SAA-C00**; Review Questions per capitolo con 40 "Choose 2", 25 "Choose 3" e 1 "Choose 4".
- **Decision**: fonte **solo per formati e tipi di domanda** (soprattutto risposte multiple a 3), come terza colonna del report. **Mai per i fatti**: molti valori sono superati (motori RDS, limiti, servizi oggi diversi); ogni fatto resta verificato sulla documentazione attuale. Protetta da copyright: solo numeri aggregati, `originality.py` la include tra i testi di confronto.
- Il PDF delle domande d'esempio SAA-C03 resta una dipendenza **facoltativa**: se l'utente lo scarica, il report aggiunge una quarta colonna.

## R4. Dove salvare tipo e qualificatore

- **Decision**: due campi obbligatori in ogni domanda di `bank.json`: `kind` (6 valori) e `qual` (7 valori). Non cambiano `updated` (metadato di classificazione, non modifica sostanziale).
- **Rationale**: sono proprietà della domanda, servono a filtri e statistiche, si validano insieme alla domanda; `compare_bank.py` resta invariato (confronta id, risposte, dominio, argomento).
- **Alternatives considered**: in `learn.json` (opzionale, l'app deve filtrare anche senza); calcolo a runtime con euristiche (troppo impreciso: R1).

## R5. Classificazione delle 626 domande

- **Decision**: uno script propone `kind` e `qual` con le regole di R1 e le parole del testo; poi revisione a mano per argomento (i casi dubbi segnati dallo script). `validate.py` controlla: valori ammessi; `qual` ≠ `none` solo se il testo contiene una formula del qualificatore (lista per qualificatore); `qual` = `none` vietato se il testo contiene una formula in maiuscolo (MOST/LEAST…); `kind` = `config` richiede un elemento di configurazione nel testo (JSON, CIDR, route, regola, policy).
- **Rationale**: classificazione ripetibile, controllata, ma con il giudizio umano finale.

## R6. "Choose three"

- **Decision**: regola di banca: 2 risposte ⇒ "(Choose two.)" e 5 opzioni; 3 risposte ⇒ "(Choose three.)" e 6 opzioni. Nell'app il numero richiesto c'è già (`answers.length`); vanno generalizzate le etichette ("Choose two" fisso → "Choose N") e i messaggi "Selezionate n/N". Le regole di lunghezza R1/R2/R4 valgono anche per 3 risposte.
- **Rationale**: allinea il simulatore alla exam guide ("two or more").

## R7. Controllo di originalità

- **Decision**: `tools/originality.py`, eseguito solo se esiste la cartella locale dei set: per ogni domanda (testo + opzioni) calcola le sequenze di 10 parole normalizzate in comune con i set e la somiglianza di Jaccard sui trigrammi di parole. **Fallisce** con più di 2 sequenze di 10 parole in comune o Jaccard ≥ 0,25 con una domanda TD (prova sulla banca: con 8 parole e tolleranza zero le frasi tecniche generiche, es. "in the same Region through a NAT gateway", davano falsi positivi); si ignorano le sequenze che compaiono in 3+ domande dei set o in 3+ domande della nostra banca (formule ricorrenti come "EC2 instances in an Auto Scaling group behind an Application Load Balancer"). Taratura: le 626 domande esistenti passano tutte; stampa solo id e punteggi, mai il testo dei set. Senza la cartella, si ferma con "set non disponibili" (non blocca `validate.py`).
- **Rationale**: misura oggettiva contro copia e parafrasi stretta; nessun testo TD in output né nel repository.

## R8. Statistiche per tipo

- **Decision**: calcolate in home da `saa_q` (risposte e giuste per domanda) raggruppando per `kind` della domanda; soglia 5 risposte; evidenziati i tipi < 70% con "Pratica su questo tipo". Nessuna chiave nuova.

## R9. Volume e composizione del blocco 1

- **Decision**: circa **80 domande nuove** sulle lacune di R2, di cui almeno 30 a risposta multipla (≥ 5 "Choose three"), almeno 20 `config`, 25 `migration` e 15 `qualifier`; ripartite per dominio ~24/21/19/16 per mantenere i pesi. I valori esatti di partenza sono quelli della classificazione rivista (T006): se servono più domande per un obiettivo, il blocco cresce. Le lacune non coperte restano nel report per i blocchi successivi.
- **Rationale**: (57 + 30) / (626 + 80) = 12,3% di risposte multiple; config da 25 a ≥ 40 (≥ 5,6%).
