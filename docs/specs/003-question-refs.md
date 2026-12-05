# Spec 003 — Fonti (`refs`) per ogni domanda

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/question-refs`) |
| Data | 2026-12-05 |
| Backlog | SPEC.md §6, Fase 1, punto 3 |
| Dipende da | spec 001 (campo `refs`), spec 002 (154 domande hanno già `refs`; `tools/check_refs.py`) |
| Sblocca | link "Fonte" per singola domanda nell'app; crescita della banca con la regola "nessun fatto senza fonte" applicata da `validate.py` |

## 1. Problema
Dopo la spec 002, 154 domande su 260 hanno `refs`. Le altre 106 citano solo la documentazione dell'argomento (`topics.json`), troppo generica per controllare un limite o un comportamento preciso. Per queste domande i fatti non sono mai stati verificati su una fonte annotata. La revisione della spec 002 ha mostrato che questo controllo trova errori veri (es. la spiegazione su DAX e le letture strongly consistent) e cambi di nome (principi di Operational Excellence).

## 2. Obiettivi
1. Tutte le 260 domande hanno `refs` con almeno un URL ufficiale AWS che conferma la risposta giusta.
2. Durante la verifica, ogni errore di contenuto trovato viene corretto e annotato (§6).
3. `validate.py` rende `refs` **obbligatorio** per tutte le domande, comprese quelle nuove.

## 3. Non obiettivi
- Non si riscrivono le opzioni: le regole R1–R4 della spec 002 devono restare a zero WARN.
- Nessuna modifica all'interfaccia. Mostrare i `refs` nell'app (link "Fonte" sotto la spiegazione) è una spec separata.
- Non si cambiano `id`, `answers`, `domain`, `topic`.

## 4. Soluzione
### 4.1 Per ogni domanda senza `refs`
1. Individuare la pagina della documentazione AWS (o la pagina prodotto/prezzi su aws.amazon.com) che conferma la risposta giusta e i valori citati.
2. Leggere il passaggio rilevante; se la domanda, la risposta o la spiegazione contraddice la fonte: correggere la **spiegazione** se basta; se è sbagliata la risposta, fermarsi e annotarlo per decidere (non si cambiano `answers` in questa spec).
3. Aggiungere `refs` (1–3 URL). Aggiornare `updated` solo se cambia il contenuto (testo, opzioni, spiegazione): aggiungere solo `refs` non è una modifica di significato.

### 4.2 `validate.py`
- `refs` passa da OPTIONAL a REQUIRED (lista non vuota, URL https sui domini ammessi), dopo che tutte le domande lo hanno.

### 4.3 `compare_bank.py`
- Oggi segnala "modified but 'updated' not changed" anche se cambia solo `refs`. Va escluso `refs` dal confronto che richiede `updated` nuovo, coerente con §4.1 punto 3.

### 4.4 Documentazione
- `QUESTION-GUIDE.md`: `refs` obbligatorio.
- `SPEC.md` §4 (modello dati) e §6 (spuntare la voce).

## 5. Criteri di accettazione
- [x] 260 domande su 260 con `refs`; `validate.py` lo richiede.
- [x] `check_refs.py` → OK (nessun URL rotto o pagina inesistente).
- [x] `validate.py` → OK, zero WARN; R3 ancora nel 15–30%.
- [x] `compare_bank.py main` → nessun errore.
- [x] Ogni correzione di contenuto è elencata in §6.
- [x] Smoke test e migration test → OK.

## 6. Note di implementazione
- 106 domande completate in due blocchi; 260/260 con `refs`, 253 URL distinti, tutti verificati con `check_refs.py`. Ogni valore citato (limiti, percentuali, tempi) è stato cercato nel testo della pagina.
- `validate.py`: `refs` è ora un campo obbligatorio (provato con una domanda senza `refs` → ERROR).
- `compare_bank.py`: aggiungere solo `refs` non richiede più un nuovo `updated`. Per questo, delle 106 domande di questa spec, solo le 5 con contenuto corretto hanno un `updated` nuovo.
- Nessuna risposta (`answers`) è risultata sbagliata. Correzioni di contenuto:
  - `q-0083`: tolto "up to about 20% less per GB" (gp3 contro gp2), che non risulta da nessuna fonte ufficiale trovata; resta "lower price per GB".
  - `q-0236`: i controlli completi di Trusted Advisor richiedono ora i piani Business Support+, Enterprise Support o Unified Operations (prima Business o Enterprise).
  - `q-0124`: l'opzione giusta "Enable traceability" diventa "Maintain traceability", il nome ufficiale del principio Security.
  - `q-0117`: nota che da aprile 2026 SSE-C è disabilitato di default per le nuove scritture sui nuovi bucket general purpose (va abilitato con PutBucketEncryption). La risposta non cambia.
  - `q-0107`: nota che il servizio si chiama ora AWS Security Hub CSPM, accanto al nuovo AWS Security Hub. La risposta d'esame resta "Security Hub".
- Durante la verifica `check_refs.py` ha dato una volta 404 su una pagina DynamoDB poi tornata disponibile: in caso di errore isolato conviene rilanciare lo script prima di cambiare l'URL.
