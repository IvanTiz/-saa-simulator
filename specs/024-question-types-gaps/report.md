# Report — Spec 024: tipi di domanda, confronto tra fonti e lacune

Solo numeri aggregati e nomi di concetti: nessun testo dei set Tutorials Dojo (TD) o della Study Guide.
Classificazione con le regole di `tools/kinds.py`, applicate allo stesso modo a tutte le fonti (TD: testo della domanda fino al "?" o a "(Select …)").

## Banca prima del blocco (626 domande, classificazione rivista)

Proposta automatica (`classify.py --propose`) + revisione manuale: 17 avvisi di qualificatore risolti (regole estese: "reduces cost the MOST", "MOST improve", "MOST manageable", "LEAST custom code", "least disruption"; "MOST likely cause/fix" non è un qualificatore), 29 domande con più segnali decise a mano (12 cambiate), regola del troubleshooting ristretta ai malfunzionamenti osservati (83 domande riportate a servizio/qualificatore/migrazione). `validate.py` → OK, 0 WARN.

| Tipo | Banca | TD (479) |
|---|---|---|
| Scelta del servizio | 60,5% | 54,3% |
| Architettura con qualificatore | 15,3% | 20,5% |
| Migrazione e ibrido | 8,6% | 13,6% |
| Troubleshooting | 4,2% | 5,8% |
| Policy e configurazioni | 6,4% | 3,8% |
| Concetto e principio | 5,0% | 2,1% |

| Qualificatore | Banca | TD |
|---|---|---|
| MOST cost-effective | 7,3% | 6,9% |
| LEAST operational overhead | 3,5% | 6,5% |
| MOST secure | 1,3% | 1,7% |
| Highly available | 1,8% | 7,7% |
| Best performance | 2,1% | 1,3% |
| Fastest / least effort | 2,4% | 2,5% |
| nessuno | 81,6% | 73,5% |

| Formato | Banca | TD |
|---|---|---|
| Scelta singola | 90,9% | 85,8% |
| Choose two | 9,1% | 13,8% |
| Choose three | 0% | 0,4% |

Domini della banca: 30,7 / 25,1 / 24,9 / 19,3%.

## Obiettivi del blocco (aggiornati con le regole definitive)

SC-005 è già rispettato (nessun tipo sotto la metà della quota TD). Obiettivi di calibrazione: migrazione ≥ 10%, qualificatore ≥ 17%, "highly available" ≥ 4%, LEAST operational overhead ≥ 5%, risposte multiple ≥ 12% con ≥ 5 Choose three, domini 30/26/24/20 ± 2.

## Lacune (research R2) — stato

Fonte: risposte giuste dei set TD vs risposte giuste della banca (`tools/td_report.py`), aree di research R2. Priorità alta = blocco 1.

| Lacuna | Area | Priorità | Fonte | Stato | Domande |
|---|---|---|---|---|---|
| DMS + Schema Conversion (CDC, eterogenea) | Migrazione e ibrido | alta | TD | chiusa | q-0668, q-0682, q-0683, q-0685 |
| DataSync (pianificazione, filtri, verifica, endpoint privati) | Migrazione e ibrido | alta | TD | chiusa | q-0627 |
| Storage Gateway: File, Volume (cached/stored), Tape | Migrazione e ibrido | alta | TD | chiusa | q-0629, q-0630, q-0663 |
| Transfer Family (SFTP/AS2, identità) | Migrazione e ibrido | alta | TD | chiusa | q-0631, q-0687 |
| AWS Data Transfer Terminal | Migrazione e ibrido | alta | TD | chiusa | q-0628 |
| Application Migration Service, 7 Rs | Migrazione e ibrido | alta | TD | chiusa | q-0632 (rehost; le altre R nella spec 025) |
| Direct Connect + VPN (resilienza, cifratura, gateway) | Migrazione e ibrido | alta | TD | chiusa | q-0633, q-0634, q-0635, q-0640 |
| EC2 Auto Scaling: policy, warm pool, lifecycle hook, health check | Compute e scaling | alta | TD | chiusa | q-0641, q-0642, q-0643, q-0644 |
| ALB: path/host routing, autenticazione, pesi, sticky, slow start | Compute e scaling | alta | TD | chiusa | q-0645, q-0646, q-0702 |
| Placement group, ENA/EFA | Compute e scaling | alta | TD | chiusa | q-0647, q-0648 |
| ECS: task role, capacity provider, service auto scaling | Container | alta | TD | chiusa | q-0649, q-0652 |
| EKS: Fargate profile, autoscaling dei nodi, ECR | Container | alta | TD | chiusa | q-0650, q-0651, q-0654, q-0669 |
| CloudWatch: allarmi, agent, Logs, metric filter | Monitoraggio | alta | TD | chiusa | q-0656, q-0662 |
| EventBridge rule/scheduler, Config remediation | Monitoraggio | alta | TD | chiusa | q-0661, q-0686 |
| Aurora: custom endpoint, Replicas, Serverless v2, Global Database | Database | alta | TD | chiusa | q-0659, q-0672 |
| Read replica vs Multi-AZ, IAM DB auth, ElastiCache AUTH/cluster mode | Database | alta | TD | chiusa | q-0660, q-0701 |
| FSx for Windows / NetApp ONTAP / Lustre | Storage file | alta | TD | chiusa | q-0627, q-0638, q-0667 |
| S3 multipart upload, Object Lock, MFA Delete | Storage file | alta | TD | chiusa | q-0657, q-0658, q-0664, q-0673, q-0703 |
| AWS Network Firewall, WAF, Directory Service | Sicurezza di rete | alta | TD | chiusa | q-0675, q-0676, q-0677, q-0688 |
| Kinesis Data Streams, Glue, Lake Formation, Redshift, EMR | Analytics | alta | TD | parziale | q-0639, q-0670, q-0671, q-0684, q-0695, q-0699 (Lake Formation: blocco successivo) |
| AppSync, Elastic Beanstalk, CloudFront Cache-Control/TTL | Altro | alta | TD | chiusa | q-0679, q-0680, q-0681 |
| Qualificatore "highly available" (7,7% TD vs 1,8% banca) | Tipo/qualificatore | alta | TD | parziale | q-0641, q-0651, q-0667, q-0682, q-0688, q-0698 + 5 domande riformulate (3,1%) |
| Choose three (0 in banca) | Formato | alta | TD, Study Guide | chiusa | q-0641, q-0664, q-0669, q-0696, q-0697 |

## Dopo il blocco 1 (705 domande: 79 nuove q-0627–q-0705 + 11 riformulate)

Tutte le domande nuove: mini-lezione (spec 023), fonti verificate, `originality.py` → 0 casi (soglie tarate: > 2 sequenze di 10 parole o Jaccard ≥ 0,25, escluse le formule presenti in 3+ domande dei set o della banca).

| Misura | Prima | Dopo | TD | Obiettivo |
|---|---|---|---|---|
| Scelta del servizio | 60,5% | 55,2% | 54,3% | — |
| Architettura con qualificatore | 15,3% | 17,0% | 20,5% | ≥ 17% ✅ |
| Migrazione e ibrido | 8,6% | 11,2% | 13,6% | ≥ 10% ✅ |
| Policy e configurazioni | 6,4% | 8,5% | 3,8% | ≥ 6% ✅ |
| Troubleshooting | 4,2% | 3,7% | 5,8% | ≥ metà TD ✅ |
| Concetto e principio | 5,0% | 4,4% | 2,1% | — |
| Risposte multiple | 9,1% | 12,3% | 14,2% | ≥ 12% ✅ |
| Choose three | 0 | 5 | 0,4% | ≥ 5 ✅ |
| Highly available | 1,8% | 3,1% | 7,7% | ≥ 4% ❌ (blocco successivo) |
| LEAST operational overhead | 3,5% | 5,0% | 6,5% | ≥ 5% ✅ |
| Domini | 30,7/25,1/24,9/19,3 | 30,2/25,4/25,1/19,3 | — | 30/26/24/20 ± 2 ✅ |

SC-005 (nessun tipo sotto la metà della quota TD): rispettato. Quota "risposta giusta più lunga" (R3): 29,9%.

### Calibrazione (US5)
11 domande senza mini-lezione con il qualificatore implicito nei requisiti: frase finale resa esplicita ("highly available" in q-0014, q-0285, q-0558, q-0575, q-0584; "LEAST operational overhead" in q-0013, q-0135, q-0140, q-0147, q-0202, q-0366). Id, risposte, dominio e argomento invariati (`compare_bank.py main` → OK); originalità → OK.

### Study Guide (1ª ed. 2017, SAA-C00)
Solo formati: 40 "Choose 2", 25 "Choose 3", 1 "Choose 4" nelle Review Questions. I fatti non sono usati (molti valori superati, es. motori RDS e limiti dell'epoca). Le domande d'esempio ufficiali SAA-C03 non erano raggiungibili da questa sessione (permessi di rete): da aggiungere se l'utente le scarica.
