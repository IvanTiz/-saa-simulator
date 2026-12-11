# Contratto: `public/learn.json`

File opzionale, UTF-8, servito come gli altri JSON e incluso nella `SHELL` del service worker. Regole di campo e validazione: [../data-model.md](../data-model.md).

```json
{
  "format": 1,
  "topics": {
    "mon": {
      "idea": "Ogni servizio di logging risponde a una domanda diversa: **chi ha fatto cosa** (API), **chi parla con chi** (rete), **come sta la risorsa** (metriche).",
      "analogy": "In un'azienda: il registro visite all'ingresso (CloudTrail), i tabulati del centralino (VPC Flow Logs), il cruscotto con le spie della macchina (CloudWatch).",
      "how": "Lo schema mostra da dove arrivano i dati: le API passano da CloudTrail, il traffico delle ENI da Flow Logs, metriche e log applicativi da CloudWatch.",
      "cmp": ["k-001"],
      "rules": ["Source/destination IP, accepted/rejected traffic → VPC Flow Logs", "Who made the API call / who deleted the bucket → CloudTrail"],
      "traps": ["La parola *malicious* non significa GuardDuty: prima capisci se devi **rilevare**, **indagare** o **bloccare**."],
      "sum": ["VPC Flow Logs → network traffic", "CloudTrail → API calls", "CloudWatch → metrics, logs, alarms"]
    }
  },
  "compare": {
    "k-001": {
      "t": "Logging and monitoring: who records what",
      "rows": [
        ["VPC Flow Logs", "IP traffic metadata of network interfaces", "Who talks to whom?", "source/destination IP, ACCEPT/REJECT"],
        ["AWS CloudTrail", "API calls and account activity", "Who did what, when?", "audit, API call, who deleted"],
        ["Amazon CloudWatch", "Metrics, logs and alarms", "How is the resource performing?", "CPU, alarm, metric, dashboard"]
      ],
      "rule": "Network traffic → VPC Flow Logs; API activity → CloudTrail; performance → CloudWatch.",
      "topics": ["mon", "vpc", "sec"],
      "refs": ["https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html"]
    }
  },
  "glossary": {
    "vpc": {
      "name": "Amazon VPC", "short": "VPC", "cat": "networking", "model": "managed", "scope": "regional",
      "one": "Isolated virtual network",
      "has": ["Subnets per AZ, route tables, internet/NAT gateways", "Security groups (stateful) and network ACLs (stateless)"],
      "hasnt": ["Does not span Regions (peering or Transit Gateway needed)", "Flow Logs do not capture packet payload"],
      "feat": [{"n": "VPC Flow Logs", "one": "Network Traffic", "alias": ["flow logs", "dstaddr"]},
               {"n": "Gateway endpoint", "one": "Private S3/DynamoDB access, no charge", "alias": ["gateway vpc endpoint"]}],
      "rel": [{"r": "confused", "to": "cloudtrail"}, {"r": "with", "to": "text:AWS Transit Gateway"}],
      "tips": ["IP di origine/destinazione, traffico ACCEPT/REJECT → **VPC Flow Logs**, non CloudTrail."],
      "map": [{"req": "Identificare la destinazione del traffico", "path": ["Amazon VPC", "VPC Flow Logs", "Flow Log Records", "dstaddr"]}],
      "notes": ["Flow Logs non è retroattivo: registra solo da quando lo abiliti."],
      "topics": ["vpc", "mon"], "cmp": ["k-001"],
      "refs": ["https://docs.aws.amazon.com/vpc/latest/userguide/flow-logs.html"]
    }
  },
  "faq": {
    "f-001": {
      "q": "Rilevare, indagare o bloccare: che servizio scelgo per il traffico malevolo?",
      "a": "Rilevare minacce → **GuardDuty**; trovare IP di origine/destinazione → **VPC Flow Logs**; vedere il contenuto dei pacchetti → **Traffic Mirroring**; bloccare → **Security Groups / Network ACL / Network Firewall**.",
      "see": ["vpc", "k-001"], "topics": ["sec", "mon"]
    }
  },
  "questions": {
    "q-0123": {
      "simple": "Flow Logs è come il tabulato del centralino: per ogni chiamata dice chi ha chiamato chi, quando e quanto è durata, ma **non** cosa vi siete detti (il contenuto dei pacchetti).",
      "kw": [{"t": "destination", "m": "serve l'IP di destinazione → campo `dstaddr`"},
             {"t": "network traffic", "m": "flussi IP, non chiamate API"}],
      "req": "Non rilevare né bloccare l'attacco, ma **identificare la destinazione** del traffico già giudicato malevolo.",
      "why": "VPC Flow Logs registra i metadati dei flussi IP delle ENI, compreso l'IP di destinazione.",
      "no": {"1": "CloudTrail registra chiamate API, non il traffico di rete: confonde **API auditing** con **network logging**.",
             "2": "CloudWatch da solo dà il volume (`NetworkOut`), non verso chi: confonde **quanto** con **dove**.",
             "3": "AWS Health riguarda eventi dei servizi AWS: confonde **service health** con **network monitoring**."},
      "rule": "Network traffic (source/destination IP) → VPC Flow Logs; API calls → CloudTrail.",
      "cmp": ["k-001"],
      "cards": ["c-040"],
      "h": "3f2a9c1e",
      "updated": "2026-12-11"
    }
  }
}
```

*(Esempio illustrativo: id di domanda, flashcard e impronta sono fittizi.)*

## Garanzie per l'app

- `format` = 1; un valore diverso o una struttura non valida → l'app ignora il file (spiegazione attuale ovunque).
- Ogni chiave di `questions` esiste in `bank.json`; ogni chiave di `no` è un indice di opzione sbagliata; ogni id in `cmp`/`cards` esiste (garantito da `validate.py`, l'app comunque salta i collegamenti mancanti).
- Testi senza HTML; markup solo `**…**` e `` `…` ``.
- Ogni `rel.to` che non inizia con `text:` e ogni voce di `see`/`gl` esiste.
- `rows` hanno sempre 4 celle; l'app mostra le intestazioni fisse "Service · What it does · Question it answers · Keywords".

## Strumenti

- `python3 tools/validate.py` — controlla `learn.json` insieme a banca, argomenti e flashcard; stampa copertura e prossimo id `k-NNN`.
- `python3 tools/lesson_stamp.py q-0123 [q-…]` — ricalcola `h` per le mini-lezioni rilette; senza argomenti elenca quelle con impronta superata.
- `python3 tools/check_refs.py` — controlla anche i `refs` di `compare`, `topics` e `glossary`.
