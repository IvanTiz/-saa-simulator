# Spec 011 — Revisione completa della banca

| Voce | Valore |
|---|---|
| Stato | Completata — 528 domande rilette (branch `feature/bank-review-1`) |
| Data | 2026-12-06 |
| Backlog | SPEC.md §6, Fase 1 |
| Dipende da | spec 010 (copertura della exam guide) |

## 1. Problema
Dopo cinque blocchi di crescita, l'utente ha chiesto una rilettura di tutte le domande prima di verificare le correzioni: ogni domanda va risolta come in esame, controllando che sia coerente con lo stile delle domande AWS e con la risposta attesa, che sia in inglese e che i fatti siano confermati dalla documentazione ufficiale.

## 2. Metodo
1. Controllo automatico della lingua: nessuna parola italiana in domande, opzioni e spiegazioni.
2. Domande q-0001 – q-0494: lette a blocchi di 60 **senza la chiave**, risposta scelta come in esame, poi confronto automatico con `answers`. Le q-0495 – q-0528, scritte nella stessa giornata, sono state ricontrollate sui fatti già verificati.
3. Per ogni dubbio, verifica sul testo della pagina AWS (servizi chiusi ai nuovi clienti, funzionalità cambiate).
4. Ricerca automatica di domande quasi duplicate (somiglianza delle risposte giuste e del testo).

## 3. Risultati
- **494/494 risposte coincidono con la chiave**: nessuna risposta errata.
- **q-0188**: chiedeva un database time series *serverless*, cioè Timestream for LiveAnalytics, per cui la documentazione ora rimanda a Timestream for InfluxDB. Riscritta su Timestream for InfluxDB (database gestito con API open source e risposte in pochi millisecondi). Il validatore blocca ora anche "Timestream for LiveAnalytics" come risposta giusta.
- **Duplicati sostituiti** (stesso id, dominio, argomento e risposta, come richiede `compare_bank.py`):
  - q-0499 (VPC sharing, già in q-0271) → Amazon VPC IP Address Manager (IPAM);
  - q-0505 (partial batch response, già in q-0290) → EventBridge API destinations;
  - q-0513 (enhanced fan-out, già in q-0341) → conversione in Parquet di Amazon Data Firehose;
  - q-0093 (ruolo IAM per EC2, già in q-0009) → EKS Pod Identity;
  - q-0492 (TTL di DynamoDB, già in q-0135) → export di DynamoDB verso S3, che non consuma RCU.
- **Varianti tenute**: q-0493 (gateway endpoint S3, simile a q-0001), q-0011/q-0123 e q-0066/q-0211 (principio Well-Architected chiesto in modo diretto e applicato a uno scenario), q-0528/q-0251 (EBS Snapshots Archive da solo e con Data Lifecycle Manager).
- **41 scenari riscritti** per un inglese più naturale: frasi di contesto aggiunte in passato per arrivare a 50 parole stavano prima del soggetto ("The company…" prima di "A company…") o lo ripetevano. Cambia solo il testo della domanda, non opzioni né risposte.

## 4. Criteri di accettazione
- [x] `validate.py` → OK, zero WARN.
- [x] `compare_bank.py main` → OK (nessun dominio, argomento o risposta cambiati).
- [x] `check_refs.py` → OK.
- [x] Smoke, migration, PWA e progress test → OK.
