# Data Model: spec 027

## 1. `guide.json` → `outscope` (nuovo)

```json
"outscope": {
  "url": "https://docs.aws.amazon.com/aws-certification/latest/solutions-architect-associate-03/saa-03-out-of-scope-services.html",
  "read": "2026-12-12",
  "items": [
    {"name": "AWS CDK", "cat": "Developer Tools", "re": "\\bCDK\\b|Cloud Development Kit"},
    {"name": "Amazon Kendra", "cat": "Machine Learning", "re": "Kendra", "note": "not listed in either list; unrelated to the exam job role"}
  ]
}
```

| Campo | Regole |
|---|---|
| `name` | Obbligatorio, unico, nome ufficiale come nella pagina. |
| `cat` | Obbligatorio, categoria della pagina. |
| `re` | Obbligatorio, regex Python e JS compilabile, case-sensitive. |
| `note` | Facoltativo, per le voci aggiunte fuori dalla pagina. |

`services[]` (spec 026) e `outscope.items[]` non devono avere nomi in comune.

## 2. `bank.json` → domanda: campo `pat` (nuovo, facoltativo)

```json
{"id": "q-0123", "...": "...", "task": "3.1", "pat": ["p-014"]}
```

| Campo | Regole |
|---|---|
| `pat` | Lista di 1–2 id esistenti in `learn.json.patterns`, senza duplicati. Se è vuoto, il campo si omette. |

Il **pilastro** non è un campo: si calcola dal dominio (1 Sicurezza, 2 Resilienza, 3 Prestazioni, 4 Costi; research R4).

Le domande cancellate (q-0155, q-0212, q-0363, q-0378, q-0518, q-0519) spariscono da `bank.json` e dalle mini-lezioni di `learn.json`.

## 3. `public/study/q-NNNN.json` (nuovo, uno per domanda)

Testo in italiano. Le opzioni si citano **solo** con segnaposto `{i}` (indice originale dell'opzione), che l'app sostituisce con la lettera della sessione. Markdown minimo: `**grassetto**` e `` `codice` ``.

```json
{
  "id": "q-0123",
  "h": "3f9a1c2b",
  "updated": "2026-12-13",
  "diff": "intermedia",
  "main": "Elastic Load Balancing - Network Load Balancer",
  "topics": "Load balancing, IP statici, allowlist dei firewall",
  "tr": {"q": "Un'azienda gestisce…", "o": ["Un record Route 53…", "…", "…", "…"]},
  "ok": {
    "why": "Soddisfa i tre requisiti…",
    "req": [["Servizio TCP", "Il NLB lavora al livello 4…"]],
    "schema": "Partner\n  │ TCP\n  ▼\n┌──────┐ …",
    "example": "Il team alloca due Elastic IP…",
    "note": "Se non specifichi gli Elastic IP…"
  },
  "an": {
    "kw": [["TCP-based", "Basato su TCP", "Livello 4 → NLB"]],
    "attr": ["**Fixed / never change**: requisito di IP statici…"],
    "verbs": "Tre vincoli, da soddisfare tutti: …",
    "impl": [["Livello 4 vs livello 7", "TCP → NLB; HTTP/HTTPS → ALB"]],
    "steps": ["TCP → load balancer di livello 4 → NLB.", "…"],
    "matrix": {
      "cols": ["TCP", "IP statici", "Indipendente dai target"],
      "rows": {"0": ["Sì", "No: cambiano con le istanze", "No"], "1": ["…"]}
    },
    "no": {"0": "Record Route 53 con gli IP delle istanze: …", "1": "…", "3": "…"},
    "deep": {"0": "L'idea di Route 53 viene da… **Il punto da ricordare:** …", "1": "…", "3": "…"},
    "cmp": {"cols": ["Soluzione", "Livello", "IP statici", "Quando sceglierla"], "rows": [["NLB con Elastic IP per AZ", "4", "Sì", "…"]]}
  },
  "rules": ["**TCP/UDP + IP statici + allowlist** → NLB con Elastic IP", "…"],
  "tree": "Serve un IP fisso per i client?\n├── Una Region, TCP/UDP → NLB + EIP per AZ\n└── …",
  "traps": ["**ALB non ha IP statici**: …", "…"],
  "refs": [["https://docs.aws.amazon.com/elasticloadbalancing/latest/network/network-load-balancers.html", "NLB e indirizzi IP"]],
  "sum": "NLB → L4, EIP per AZ…\nALB → L7…"
}
```

**Campi e regole** (controllati da `tools/study_check.py`):

| Campo | Regole |
|---|---|
| `id` | Uguale al nome del file. Esiste in `bank.json`. |
| `h` | 8 esadecimali: impronta di domanda, opzioni e risposte. La gestisce `study_stamp.py`. |
| `updated` | Data ISO. |
| `diff` | `base`, `intermedia` o `avanzata`. |
| `main` | Servizio o concetto principale. 1–120 caratteri. |
| `topics` | 1–160 caratteri. |
| `tr.q` | Obbligatorio. Contiene "(Scegline due/tre.)" se la domanda è multipla. |
| `tr.o` | Stessa lunghezza di `options`. |
| `ok.why`, `ok.example` | Obbligatori. |
| `ok.req` | ≥ 2 righe [requisito, come]. |
| `ok.schema` | Obbligatorio. Testo preformattato, righe ≤ 60 caratteri, così sta a 360 px con scroll locale minimo. |
| `ok.note` | Facoltativo. |
| `an.kw` | ≥ 3 terne [originale, traduzione, indicazione]. Ogni `originale` è una sottostringa (case-insensitive) della domanda. |
| `an.attr` | ≥ 1 voce. |
| `an.verbs` | Obbligatorio. |
| `an.impl` | ≥ 2 coppie. |
| `an.steps` | ≥ 3 passi. |
| `an.matrix.cols` | ≥ 2 colonne. |
| `an.matrix.rows` | Una riga per **ogni** opzione (chiave = indice come stringa), ognuna con `len(cols)` celle. |
| `an.no` | Chiavi = esattamente gli indici delle opzioni **sbagliate**. |
| `an.deep` | Chiavi = esattamente gli indici delle opzioni **sbagliate**. Ogni voce è un "perché non questa": idea che porta a sceglierla, motivi per cui non va, punto da ricordare. |
| `an.cmp` | Tabella ≥ 3 righe, ogni riga con `len(cols)` celle. |
| `rules` | ≥ 1 voce. |
| `tree` | Obbligatorio. Testo preformattato. |
| `traps` | ≥ 2 voci. |
| `refs` | ≥ 1 coppia [url, argomento]. Host `docs.aws.amazon.com` o `aws.amazon.com`. Verificati da `check_refs.py`. |
| `sum` | Obbligatorio. Testo preformattato. |
| chiavi vietate | `flash`, `cards`, `flashcards`. |
| segnaposto | `{i}` con `0 ≤ i < len(options)`, ammessi in tutti i testi tranne `tr`. Mai lettere A/B/C… isolate come riferimento a un'opzione (euristica `\b[A-F]\.` → WARN). |
| lunghezza | Somma dei testi ≤ 12.000 caratteri. Celle delle tabelle ≤ 200. |

## 4. `public/study/index.json` (nuovo)

```json
{"n": 2, "ids": ["q-0123", "q-0965"]}
```

Si rigenera con `tools/study_check.py --index`. Il controllo verifica che `ids` coincida con i file presenti, ordinati, e che `n` sia uguale alla lunghezza di `ids`.

## 5. Registro della verifica: `specs/027-study-explanations/verification.md`

Una tabella per argomento:

| id | mia risposta | registrata | esito | nota e fonte |
|---|---|---|---|---|
| q-0001 | 2 | 2 | OK | |
| q-0042 | 1 | 3 | corretta | Testo corretto: … (https://docs.aws.amazon.com/…) |

Esiti ammessi: `OK`, `corretta`, `sostituita`, `cancellata`.

## 6. `localStorage`

Nessuna chiave nuova e nessun cambio di struttura. Gli id cancellati presenti nei progressi vengono già ignorati dai filtri esistenti (`BY_ID`).
