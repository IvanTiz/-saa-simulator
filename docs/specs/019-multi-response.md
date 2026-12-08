# Spec 019 — Più domande a risposta multipla

| Voce | Valore |
|---|---|
| Stato | Completata — 40 domande, totale 626 (branch `feature/multi-response`) |
| Data | 2026-12-08 |
| Backlog | SPEC.md §6, Fase 1 |
| Dipende da | spec 002 (bilanciamento delle opzioni), spec 006 (scenari lunghi), spec 014 (modello di stile) |

## 1. Problema
La banca aveva solo 17 domande "Choose two" su 586 (2,9%): circa 2 per esame simulato. La exam guide SAA-C03 prevede domande a risposta multipla ("two or more correct responses out of five or more response options") e all'esame ne capitano diverse. Sono più difficili: non c'è punteggio parziale, servono entrambe le risposte giuste.

## 2. Scelte
- **Solo "Choose two"**, 5 opzioni e 2 risposte giuste, come le domande esistenti. "Choose three" è raro all'esame Associate e richiederebbe modifiche all'app (etichetta "Choose two" fissa) e a `validate.py`: rimandato.
- **Distribuzione per dominio 12/10/10/8**, vicina ai pesi d'esame (30/26/24/20%).
- **Argomenti:** combinazioni tipiche dell'esame (due passi che insieme risolvono lo scenario: ruolo + trust policy, NAT gateway + route, snapshot cifrato + restore, scheduled + target tracking, Savings Plan + Spot…), con una domanda in più per gli argomenti meno coperti (`infra`, `sgnacl`, `iac`, `wa`, `cont`).
- **Distrattori:** servizi reali nel posto sbagliato (deny nei security group, GuardDuty per bloccare SQL injection, Global Accelerator davanti a S3, DAX davanti a RDS, Memcached sorted sets…).
- **Regola dei 3 mesi:** nessun valore recente nelle risposte; niente gp3 a 80.000 IOPS né timeout Lambda di 30 minuti.

## 3. Domande (q-0587 – q-0626)
| Dominio | Domande | Concetti |
|---|---|---|
| 1 Secure | 12 | ruolo cross-account, SSE-KMS + rotazione, WAF (SQLi + rate-based), NACL deny / WAF IP set, instance profile, NAT gateway per AZ, Macie + Block Public Access, organization trail + SCP, cifratura RDS esistente, HTTPS con ACM + redirect, aws:SourceVpce, Secrets Manager con rotazione |
| 2 Resilient | 10 | ASG multi-AZ + health check ELB, Aurora Replica + global database, visibility timeout + DLQ, failover Route 53 verso sito S3, versioning + scadenza delle versioni non correnti, AWS Backup con copia cross-Region, ECS su Fargate + ALB, Availability Zones, change set + DeletionPolicy, regole EventBridge + archive/replay |
| 3 High-Performing | 10 | DAX + on-demand, CloudFront + Transfer Acceleration, cluster placement group + EFA, RDS Proxy + read replica, Kinesis Data Streams + Firehose, FSx for Windows + FSx for Lustre, scheduled + target tracking, cache API Gateway + usage plan, instance store, ElastiCache sorted sets + lazy loading |
| 4 Cost-Optimized | 8 | Compute Savings Plan + Spot, gateway endpoint S3 e DynamoDB, tag di allocazione + Budgets, provisioned + Standard-IA, Graviton + Compute Optimizer, Lambda arm64 + memoria, EFS lifecycle + One Zone, principi del pilastro Cost Optimization |

Totale per dominio: 192/157/156/121 (31/25/25/19%). Risposte multiple: 57 su 626 (9%), circa 6 per esame simulato.

## 4. Criteri di accettazione
- [x] `validate.py` → OK, zero WARN; la giusta è la più lunga nel 27% delle domande (R3 tra 15% e 30%).
- [x] `compare_bank.py main` → OK (0 modificate, 40 aggiunte).
- [x] `check_refs.py` → OK (602 URL).
- [x] Smoke, migration, PWA, progress, exam, sync e study test → OK.
