# Spec 005 — Crescita della banca domande

| Voce | Valore |
|---|---|
| Stato | In corso — blocco 1 completato (branch `feature/bank-growth-1`) |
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
| 2+ | circa 30 ciascuno | argomenti più frequenti all'esame, con priorità al dominio 2 (Resilient, oggi 24% contro 26%), fino a 350–400 | da fare |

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

