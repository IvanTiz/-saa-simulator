# 035 — Lacune dai set di pratica e opzioni più realistiche (23/12/2026)

## Perché
L'utente ha chiesto di confrontare la banca con i set di pratica acquistati (479 domande, cartella esclusa da git) e di usarli per colmare le lacune e migliorare le domande esistenti. Il repository e il sito sono pubblici: i set servono solo per ricavare i **concetti**; nessun testo, scenario o opzione è stato copiato o riadattato (`tools/originality.py` → 0 casi).

## Metodo
Ogni domanda dei set confrontata con la banca per somiglianza di termini; le meno coperte lette a mano e verificate con una ricerca nella banca. Escluse le voci già coperte, i servizi fuori dalla guida e quelli chiusi ai nuovi clienti.

## Domande nuove
| id | Concetto | Task |
|---|---|---|
| `q-0987` | ALB con target group gRPC | 3.2 |
| `q-0988` | Access log dell'ALB con Athena | 2.2 |
| `q-0989` | Canary release in API Gateway | 2.1 |
| `q-0990` | Failover RDS e cache DNS | 2.2 |
| `q-0991` | CloudFront signed cookies | 1.2 |
| `q-0992` | RDS Enhanced Monitoring | 3.3 |
| `q-0993` | Snapshot Redshift in un'altra Region | 2.2 |
| `q-0994` | CreationPolicy e cfn-signal | 2.1 |
| `q-0995` | Task ECS avviato da un evento S3 | 2.1 |

La banca passa a 769 domande.

## Domande migliorate
`q-0068`, `q-0129`, `q-0164`, `q-0168`, `q-0267`, `q-0387`: le opzioni erano solo nomi, ora descrivono una scelta completa (stesse risposte). `q-0177`: nota aggiornata sul numero di GET per prefisso S3.
