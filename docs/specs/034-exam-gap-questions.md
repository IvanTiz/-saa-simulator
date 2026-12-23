# 034 — Domande sui concetti mancanti (23/12/2026)

## Perché
L'utente ha chiesto di verificare con un reviewer se la banca è conforme all'esame, partendo dalle 10 domande d'esempio ufficiali AWS (PDF 2022) e da campioni gratuiti, e poi di aggiungere le domande sui concetti mancanti. Nessun sito di dump è stato usato; il materiale di terzi è servito solo per l'analisi.

## Esito della review
- 80 domande estratte a caso con i pesi dei domini e risolte alla cieca da un reviewer AI: 80 risposte uguali alla chiave. Il dato riguarda le chiavi, non la difficoltà.
- Dei 10 concetti del PDF ufficiale: 3 mancavano (ENI secondaria, On-Demand per picchi non interrompibili, instance warmup), 2 erano coperti poco (CORS, chiavi conservate fuori da AWS).
- Opzioni più corte di quelle ufficiali: media 9,4 parole contro 16,7. Riguarda soprattutto le domande più vecchie (`q-0001`–`q-0300`: 6,7 parole). **Non corretto qui.**
- Domande di puro richiamo (principi Well-Architected, "which statement is correct") poco simili a quelle ufficiali: utili per il ripasso.

## Domande nuove
| id | Concetto | Task |
|---|---|---|
| `q-0977` | Failover con una ENI secondaria | 2.2 |
| `q-0978` | Instance warmup nello step scaling | 3.2 |
| `q-0979` | On-Demand per un picco non interrompibile | 4.2 |
| `q-0980` | Step scaling con più scaglioni | 3.2 |
| `q-0981` | Cifratura lato client | 1.3 |
| `q-0982` | SSE-C e client-side (Choose two) | 1.3 |
| `q-0983` | Oggetti SSE-KMS con `aws/s3` letti da un altro account | 1.3 |
| `q-0984` | Lambda authorizer | 1.2 |
| `q-0985` | CORS per upload dal browser | 1.2 |
| `q-0986` | Coda SQS tra web tier EC2 e RDS | 2.1 |

Ognuna ha mini-lezione e spiegazione di studio. Le opzioni sono azioni complete, come negli esempi ufficiali. La banca passa a 760 domande.

## Correzioni
- `q-0436`: anche le chiavi multi-Region possono avere materiale importato; la rotazione automatica vale solo per il materiale generato da KMS.
- `q-0549`: chi riceve una dashboard condivisa può interrogare tutte le metriche CloudWatch dell'account, quindi il testo non parla più di "least privilege".

## Voci del reviewer non aggiunte
VPC peering, Lake Formation, DynamoDB Streams, costi di rete (task 4.4) e dei database (task 4.3): già coperti. Snow Family: chiusa ai nuovi clienti.
