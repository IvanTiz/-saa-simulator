# Spec 005 — Crescita della banca domande

| Voce | Valore |
|---|---|
| Stato | Completata — blocchi 1–3, 350 domande (branch `feature/bank-growth-3`) |
| Data | 2026-12-05 |
| Backlog | SPEC.md §6, Fase 1, punto 4 |
| Dipende da | spec 002 (regole di lunghezza), spec 003 (`refs` obbligatorio) |

## 1. Problema
11 argomenti su 22 hanno meno di 10 domande (infra 4, vpc 5, iac 6, sgnacl 7, cont 7, mon 8, dr 8, ebs 9, cost 9). Con così poche domande il ripasso di un argomento finisce presto e si imparano le risposte a memoria. Il totale (260) è sotto l'obiettivo di 350–400.

## 2. Obiettivi
1. Ogni argomento ha almeno 10 domande.
2. Arrivare a 350–400 domande, a blocchi di circa 30, con la distribuzione per dominio vicina ai pesi d'esame SAA-C03 (30% / 26% / 24% / 20%).
3. Ogni domanda nuova rispetta `docs/QUESTION-GUIDE.md`: scenario, distrattori reali, regole di lunghezza R1–R4, `refs` verificati, regola dei 3 mesi, nessun servizio dismesso come risposta.

## 3. Non obiettivi
- Nessuna modifica all'app o alle domande esistenti.
- Nessun nuovo argomento in `topics.json`.

## 4. Metodo (per ogni blocco)
1. Scegliere i concetti mancanti negli argomenti più scarsi, evitando duplicati delle domande esistenti.
2. Verificare ogni fatto sulla documentazione AWS **prima** di scrivere la domanda, cercando il passaggio nel testo della pagina.
3. Scrivere le domande, con `id` da `q-0261` in poi, `updated` = data del blocco, `refs` = pagine usate.
4. Controlli: `validate.py` (OK, zero WARN, R3 nel 15–30%), `compare_bank.py main` (nessun id esistente modificato), `check_refs.py`, smoke e migration test.
5. Un commit per blocco.

## 5. Blocchi
| Blocco | Domande | Contenuto | Stato |
|---|---|---|---|
| 1 | q-0261 – q-0287 (27) | porta a 10 domande infra, vpc, iac, sgnacl, cont, mon, dr, ebs, cost | completato |
| 2 | q-0288 – q-0317 (30) | dominio 2 (14), dominio 1 (10), dominio 4 (5), dominio 3 (1) per avvicinare i pesi d'esame | completato |
| 3 | q-0318 – q-0350 (33) | dominio 1 (13), dominio 2 (9), dominio 3 (5), dominio 4 (6): totale 350 con i pesi d'esame | completato |
| oltre | — | eventuale crescita verso 400 con una nuova spec | — |

## 6. Criteri di accettazione (blocco 1)
- [x] Tutti gli argomenti hanno almeno 10 domande.
- [x] `validate.py` → OK, zero WARN.
- [x] `compare_bank.py main` → nessun errore (gli id esistenti sono invariati; i nuovi sono solo aggiunti).
- [x] `check_refs.py` → OK.
- [x] Smoke test e migration test → OK.

## 7. Note di implementazione (blocco 1)
- 27 domande (q-0261 – q-0287), 24 a risposta singola e 3 "Choose two"; dominio 1: 14, dominio 2: 7, dominio 3: 5, dominio 4: 1. Totale 287; giusta più lunga nel 21%.
- `compare_bank.py` accetta ora domande aggiunte con `id` superiori al massimo del ref di confronto; un `id` riusato o inferiore resta un errore.
- Ogni fatto è stato cercato nel testo della pagina AWS prima di scrivere la domanda. Tre frasi delle spiegazioni, non confermate alla lettera, sono state riformulate con le parole della documentazione (Wavelength, replica RDS cross-Region, cifratura EBS di default).
- Concetti nuovi: AZ ID, stabilità statica (N+1 tra AZ), Wavelength, edge location, IAM globale, residenza dei dati; egress-only IGW, CIDR secondario, attributi DNS del VPC, NAT gateway nella subnet sbagliata, VPC sharing; StackSets con deploy automatico, drift detection, Patch Manager, EC2 Image Builder; stato dei security group, SG dell'ALB come sorgente, caratteristiche delle NACL; task role ECS, EKS su Fargate, segreti nei task ECS; metric filter, organization trail; S3 RTC, replica RDS cross-Region; cifratura EBS di default; consolidated billing.

## 8. Note di implementazione (blocco 2)
- 30 domande (q-0288 – q-0317), tutte a risposta singola. Totale 317; per dominio 92/82/79/64 (29/26/25/20%); giusta più lunga nel 24%.
- Al primo inserimento 7 domande violavano R1 (giusta troppo lunga): opzioni riequilibrate prima del commit, senza cambiare le risposte.
- Una frase della spiegazione di q-0304 (snapshot con chiave AWS managed) riformulata con le parole della documentazione.
- Concetti nuovi: replay di EventBridge, destinazioni on-failure di Lambda, partial batch response SQS, cross-zone dell'NLB, health check grace period, Evaluate target health, failover Aurora senza repliche, Multi-AZ DB cluster, delete marker, consistenza forte di S3, Capacity Rebalancing, replica EFS, resilienza Direct Connect, instance store allo stop; aws:SourceVpce, legal hold, condivisione di snapshot cifrati, external ID, aws:MultiFactorAuthPresent, aws:RequestedRegion, rds.force_ssl, endpoint policy, Redirect HTTP to HTTPS, data event S3; S3 Bucket Keys, durata minima di Deep Archive, Aurora Serverless v2 a 0 ACU, Redshift Serverless, costo degli IPv4 pubblici; partition key ad alta cardinalità.

## 9. Note di implementazione (blocco 3)
- 33 domande (q-0318 – q-0350), tutte a risposta singola. Totale 350; per dominio 105/91/84/70 (30/26/24/20%, uguale ai pesi d'esame); giusta più lunga nel 25%.
- Al primo inserimento 11 domande violavano R1: opzioni riequilibrate prima del commit, senza cambiare le risposte.
- Due concetti scartati perché la documentazione non li confermava alla lettera (Spot per i task node EMR, Lambda in più subnet per l'alta disponibilità), sostituiti con ALB su almeno due AZ e Database Savings Plans.
- Novità trovate durante la verifica:
  - **EBS multi-AZ volumes**, lanciati il 30 novembre 2026: meno di 3 mesi prima dell'esame, quindi solo come nota (q-0173 e nuova q-0333); la risposta d'esame resta "un volume EBS vive in una AZ".
  - **Database Savings Plans**, lanciati il 2 dicembre 2025 (oltre 3 mesi): usati come risposta in q-0350 e citati come nota in q-0239.
- q-0173 e q-0239 ricevono solo note e `refs`; il loro `updated` era già 2026-12-05 (spec 002), per questo `compare_bank.py` mostra un avviso innocuo "updated not changed".

