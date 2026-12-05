# Spec 007 — Argomenti mancanti rispetto alle note di studio

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/gap-topics`) |
| Data | 2026-12-05 |
| Dipende da | spec 005 (crescita della banca), spec 006 (formato scenario) |

## 1. Problema
Confrontando la banca con le note di studio personali dell'utente (export Notion, settembre 2024, 202 argomenti), alcuni argomenti del programma SAA-C03 non avevano nessuna domanda o una sola. Le note **non** sono usate come fonte né copiate: servono solo come elenco di controllo. Ogni fatto viene dalla documentazione AWS attuale.

## 2. Obiettivi
1. Una domanda in formato scenario (50–90 parole) per ogni argomento mancante ancora valido.
2. Escludere gli argomenti dismessi o chiusi ai nuovi clienti, e aggiungerli a `RETIRED` in `validate.py`.

## 3. Verifica degli argomenti (2026-12-05)
| Argomento | Esito |
|---|---|
| IAM credential report, EC2 Instance Connect Endpoint, Lake Formation, S3 CORS, AD Connector | domanda nuova (dominio 1) |
| AWS Application Migration Service, NAT gateway invece di NAT instance | domanda nuova (dominio 2) |
| EC2 hibernation, EFA, RAID 0 su EBS, file con versione e invalidazione CloudFront, IP-based routing, AWS Cloud Map, Karpenter, RDS Custom, FSx for OpenZFS | domanda nuova (dominio 3) |
| AWS Application Discovery Service | **escluso**: non più aperto ai nuovi clienti (AWS indica AWS Transform) |
| AWS Migration Hub | **escluso**: non più aperto ai nuovi clienti dal 7/11/2025 |
| Migration Evaluator, price class di CloudFront | **esclusi per ora**: pagine della documentazione non verificabili (per CloudFront ora esistono anche i flat-rate pricing plans) |
| Snow Family, S3 Select, Object Lambda, Pinpoint, QLDB, App Runner | esclusi: già in `RETIRED` |

## 4. Criteri di accettazione
- [x] 16 domande nuove (q-0351 – q-0366), formato scenario, `refs` verificati.
- [x] `validate.py` → OK, zero WARN, R3 nel 15–30%, media scenario ≥ 55 parole.
- [x] `compare_bank.py main` → nessun errore; `check_refs.py` → OK.
- [x] Smoke e migration test → OK.

## 5. Note di implementazione
- 16 domande (q-0351 – q-0366): dominio 1: 5, dominio 2: 2, dominio 3: 9. Totale 366; per dominio 110/93/93/70 (30/25/25/19%); media scenario 56 parole; giusta più lunga nel 27%.
- Al primo inserimento q-0354 violava R1 e la quota R3 era salita al 29%: opzioni di 6 domande riequilibrate prima del commit.
- `RETIRED` in `validate.py`: aggiunti Application Discovery Service e Migration Hub.
- `topics.json`: un punto di ripasso nuovo in 10 schede (iam, ec2, data, s3, files, vpc, ebs, edge, cont, db) con i concetti di questa spec, scritti da zero.

