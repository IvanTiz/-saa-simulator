# Data model: Esame della settimana finale (spec 028)

Nessuna chiave nuova in `localStorage`, nessun cambio di `PDEF`, `parseProg()` o `format` (FR-014).

## Input della composizione (letti, mai scritti da `final.js`)

| Dato | Origine | Uso |
|---|---|---|
| banca | `bank.json` → `B` | `id`, `domain`, `topic`, `task` |
| stato per domanda | `saa_q` → `{n, c, f, r, d}` | mai viste (`n` = 0), meno viste, proporzione `c/n` nel ripasso, statistiche per task |
| lista di ripasso | `saa_wrong` (id) | fonte "ripasso"; id sconosciuti ignorati |
| statistiche per argomento | `saa_topic` → `{c, n}` | argomenti deboli (`n ≥ 10`, `c/n < 0.7`) |

## Fonte

| Codice | Nome (UI) | Tetto per dominio |
|---|---|---|
| `r` | Ripasso | `round(0.4·M)` → 8/7/6/5 |
| `w` | Punti deboli | `round(0.3·M)` + posti liberi del ripasso |
| `u` | Mai viste | posti rimasti |
| `o` | Altre | riempimento finale |

## Esame finale in corso (`saa_exam`, esteso)

```text
{ v: 1, end, cur, k: "final", dur: 7800000,
  items: [ { id, o, sel, f, ms, s: "r"|"w"|"u"|"o" }, … 65 ] }
```

- `k: "final"` si aggiunge a `"exam"` e `"sprint"`; un valore sconosciuto torna a `"exam"`.
- `s` è opzionale (esami salvati prima della 028 non lo hanno); se presente deve essere uno dei quattro codici, altrimenti il salvataggio è scartato come oggi.
- Non è esportato né sincronizzato (non è in `PDEF`).

### Transizioni

`nessuno` → (Esame finale) → `in corso` → (consegna o tempo scaduto) → `consegnato` (`track()`, storico, `clearExam()`); `in corso` → (Abbandona) → `nessuno`. Un solo esame o sprint in corso alla volta (FR-011).

## Voce di storico (`saa_hist`)

Invariata: `{t, m, c, n, s, u}` con `m = "Finale"`. Conta come "Esame" in `ready()` (medie e ultimo esame).

## Validazioni

- 65 id distinti; per dominio esattamente 20/17/15/13.
- Ogni id esiste nella banca; ogni item ha una fonte.
- Ripasso ≤ tetto del dominio; nessuna domanda in due fonti.

## Dominio (stato calcolato, US4)

Nessun dato salvato: si ricalcola da `saa_q` e dalla banca a ogni apertura del pannello.

| Campo | Regola |
|---|---|
| `viste` | % delle domande del dominio con `saa_q[id].n > 0` |
| `giuste` | `Σc / Σn` sulle domande viste del dominio, in %; nessuna risposta → `–` |
| `superato` | `viste ≥ 80` e `giuste ≥ 75` (`DOM_PASS`, research R9) |
