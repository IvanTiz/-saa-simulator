# Spec 013 — Rinforzo sugli argomenti scelti dall'utente

| Voce | Valore |
|---|---|
| Stato | Completata — 25 domande, totale 553 (branch `feature/bank-growth-6`) |
| Data | 2026-12-06 |
| Backlog | SPEC.md §6, Fase 1 |
| Dipende da | spec 010 (copertura della exam guide), spec 011 (revisione) |

## 1. Problema
L'utente si esercita anche con altro materiale e ha indicato 14 argomenti su cui vuole più pratica: ispezione del traffico, Global Accelerator rispetto a CloudFront, routing di Route 53, VPC endpoint, EBS/EFS/FSx, migrazione dei dati, classi S3 e lifecycle, Secrets Manager rispetto a Parameter Store, IAM Identity Center e Active Directory, Organizations e policy, condivisione con chi non ha un account AWS, riduzione dei costi di risorse poco usate, strumenti di costo.

Il materiale dell'utente contiene domande riprese da ExamTopics (domande d'esame trapelate): non viene copiato né riformulato (vedi la regola sui dump). Ne viene preso solo lo **stile**, che è quello dell'esame e delle domande d'esempio ufficiali AWS: opzioni composte da passi concreti ("Create… Configure… Use…") e richieste come "with the LEAST operational overhead".

## 2. Contenuto (q-0529 – q-0553)
- Rete: Network Firewall con le route table verso il firewall endpoint, appliance mode del transit gateway, CloudFront con più origini e cache behavior per percorso, traffic dial di Global Accelerator, Global Accelerator rispetto a CloudFront per una API con POST (l'origin failover di CloudFront vale solo per GET, HEAD e OPTIONS), geolocation con record di default, latency record con health check, gateway endpoint S3 solo nella stessa Region, interface endpoint per Session Manager senza internet.
- Storage: access point EFS, gp3 fino a 80.000 IOPS (settembre 2025) rispetto a io2, DataSync con limite di banda verso EFS, durata minima di 90 giorni di Glacier Instant Retrieval.
- Sicurezza: segreto di Secrets Manager letto tramite riferimento di Parameter Store, parametri advanced fino a 8 KB, accesso a un segreto da un altro account (resource policy e chiave KMS customer managed), IAM Identity Center con IdP esterno e SCIM, IAM Identity Center con AD Connector, aws:PrincipalOrgPaths, valutazione delle SCP a ogni livello, condivisione di un dashboard CloudWatch per email, condivisione di un dashboard QuickSight con row-level security.
- Costi: RDS fermata che si riavvia dopo 7 giorni (snapshot ed eliminazione per lunghi periodi di inattività), Cost Explorer per tipo di istanza e usage type, budget di utilizzo dei Savings Plans.

## 3. Note di implementazione
- Per dominio nel blocco: 14/2/4/5 (gli argomenti scelti sono soprattutto di sicurezza); totale 171/137/139/106 (31/25/25/19%). La risposta giusta è la più lunga in 7 domande su 25 dopo aver allungato alcuni distrattori; nella banca il 24%.
- Novità trovate durante la verifica: CloudFront offre IP statici anycast (quindi "serve un IP statico" non basta più a scegliere Global Accelerator per HTTP; q-0050 e q-0190 restano corrette perché riguardano UDP e TCP); QuickSight continua come AWS Quick Sight dentro AWS Quick (nota aggiunta a q-0200 e q-0550); volumi EBS Adaptive gp3a/io2a (gennaio 2026), non usati nelle risposte.

## 4. Criteri di accettazione
- [x] `validate.py` → OK, zero WARN.
- [x] `compare_bank.py main` → OK (25 aggiunte, nota in q-0200).
- [x] `check_refs.py` → OK (561 URL).
- [x] Smoke, migration, PWA, progress ed exam test → OK.
