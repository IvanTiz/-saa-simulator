# 033 — Correzioni dalla review di codice e contenuti (22/12/2026)

## Perché
Review del codice delle spec 028–032 e dei contenuti, chiesta dall'utente. Durante il lavoro l'utente ha precisato: serve solo il materiale sui servizi dell'esame SAA-C03.

## App
1. Ripresa dell'Esame finale senza `Object.hasOwn` (iOS prima di 15.4).
2. Le date scritte e non salvate restano quando il pannello si ridisegna.
3. Il passo dei pattern c'è anche senza `learn.json`: un dominio non risulta completato per errore.
4. Voce della checklist `w2.path` al posto di `w2.weak`: la vecchia spunta non vale più.
5. Filtri di pratica senza domande: messaggio al posto del silenzio.
6. Verifica di dominio: il risultato usa la soglia del 75%, come il percorso.
7. File vecchi e nuovi mescolati dopo un aggiornamento: l'app parte anche senza `final.js` o con un `index.html` precedente.
8. Un dominio aperto mentre il pannello si ridisegna resta aperto.

Test: `tests/review_test.py`.

## Contenuti (verificati sulla documentazione AWS il 22/12/2026)
- `q-0014`: tolto il riferimento a "option B" (le opzioni sono mescolate).
- `q-0122`: la regola `encrypted-volumes` valuta solo i volumi collegati.
- `q-0200`: nome di QuickSight chiarito.
- `q-0365`: RDS Custom for SQL Server (la versione Oracle termina il supporto il 31/03/2027).
- `q-0440`: trail in S3 con Object Lock e Athena (CloudTrail Lake è chiuso ai nuovi clienti dal 31/05/2026).
- `q-0634`: limite di 1,25 Gbps riferito ai tunnel standard (esistono tunnel fino a 5 Gbps).
- `q-0652`: FARGATE con weight 1, perché secondo la documentazione un provider con weight 0 non riceve task.
- Glossario e pattern: oggetti S3 fino a 50 TB, piani di Trusted Advisor, chiamate di rete di CloudFront Functions.

## Domande tolte
La risposta giusta era un servizio che la guida non elenca: `q-0379` Resilience Hub, `q-0389` MemoryDB, `q-0412` Application Recovery Controller, `q-0428` Cost Optimization Hub, `q-0438` Security Lake, `q-0439` Audit Manager, `q-0472` Verified Access, `q-0510` Cloud WAN, `q-0526` Billing Conductor, `q-0628` Data Transfer Terminal. Tolti anche i richiami in lezioni, pattern, laboratori e tabelle di confronto. Gli id non si riusano.

Secondo gruppo, deciso dall'utente il 23/12/2026: `q-0128` Local Zones, `q-0152` Elastic Disaster Recovery, `q-0188` Timestream, `q-0233` Pricing Calculator, `q-0234` Cost Anomaly Detection, `q-0236` Trusted Advisor, `q-0497` e `q-0511` VPC Lattice, `q-0520` e `q-0679` AppSync. La banca passa a 750 domande.
- VPC Lattice, AppSync ed Elastic Disaster Recovery non compaiono in nessun'altra domanda come opzione: tolti anche il pattern `p-084`, le schede del glossario `appsync` ed `elastic-disaster-recovery` e i richiami in lezioni, spiegazioni e diagramma `p-117`. Resta solo la citazione di AppSync tra le integrazioni di WAF.
- Trusted Advisor, Pricing Calculator, Cost Anomaly Detection, Local Zones e Timestream restano come distrattori in altre domande: restano anche le schede e i confronti che spiegano perché sono sbagliati.
