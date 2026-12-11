# Contratto: Markdown esportato dal glossario

Generato nel browser dai dati di `learn.json` (filtro corrente o tutto). Nome file: `saa-glossario-AAAA-MM-GG.md`, UTF-8, fine riga `\n`. Nessun dato personale (niente `localStorage`).

## Struttura

````markdown
# Glossario SAA-C03

Esportato il 2026-12-11 · 42 schede · filtro: tutte le categorie

## 🎯 Sintesi da memorizzare

### Monitoring

```text
AWS CloudTrail    → API Calls
Amazon CloudWatch → Metrics, Logs, Alarms
AWS Config        → Resource Configuration
```

### Networking

```text
Amazon VPC        → Isolated virtual network
  VPC Flow Logs   → Network Traffic
  Gateway endpoint → Private S3/DynamoDB access, no charge
```

## Schede

### Amazon VPC

**Tipo:** Networking · managed · regional

```text
Amazon VPC → Isolated virtual network
```

**Cosa ha**
- Subnets per AZ, route tables, internet/NAT gateways
- …

**Cosa non ha / non fa**
- ✕ Does not span Regions (peering or Transit Gateway needed)
- …

**Funzionalità chiave**
- **VPC Flow Logs** → Network Traffic
- …

**Correlazioni**
- Spesso confuso con: AWS CloudTrail
- Si usa con: AWS Transit Gateway

**Trucchi per l'esame**
- IP di origine/destinazione, traffico ACCEPT/REJECT → **VPC Flow Logs**, non CloudTrail.

**Mapping Requisito → Servizio → Funzionalità**

```text
Identificare la destinazione del traffico
    └── Amazon VPC
         └── VPC Flow Logs
              └── Flow Log Records
                   └── dstaddr
```

**Note**
- Flow Logs non è retroattivo: registra solo da quando lo abiliti.

**Confronti:** Logging and monitoring: who records what

**Fonti:** [flow-logs](https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html)

---

## FAQ

### Rilevare, indagare o bloccare: che servizio scelgo per il traffico malevolo?

Rilevare minacce → **GuardDuty**; …

Vedi: Amazon VPC · Logging and monitoring: who records what

## Confronti

### Logging and monitoring: who records what

| Service | What it does | Question it answers | Keywords |
|---|---|---|---|
| VPC Flow Logs | IP traffic metadata of network interfaces | Who talks to whom? | source/destination IP, ACCEPT/REJECT |

> Network traffic → VPC Flow Logs; API activity → CloudTrail; performance → CloudWatch.
````

## Regole

- **Sintesi**: un blocco ```` ```text ```` per categoria (ordine fisso delle categorie del data-model), servizi in ordine alfabetico; frecce allineate con spazi al nome più lungo del blocco; funzionalità indentate di 2 spazi sotto il servizio.
- **Alberi**: ogni livello indentato di 5 spazi rispetto al precedente (il primo di 4), prefisso `└── `, come nell'esempio dell'utente.
- **Sezioni vuote** (nessuna funzionalità, nessuna nota, nessun confronto): omesse.
- **Escape**: nei testi fuori dai blocchi `text` si fa l'escape di `|` nelle celle di tabella; `**…**` e `` `…` `` dei dati restano Markdown; nei blocchi `text` il markup viene tolto (testo semplice).
- **Correlazioni**: nome della scheda di destinazione (o il testo dopo `text:`), raggruppate per tipo con le etichette italiane dell'interfaccia.
- **Badge**: `st: closed` → riga `> ⚠️ Not for new customers / retired: never the correct answer.` subito sotto il titolo.
- I confronti inclusi sono solo quelli citati dalle schede esportate.
