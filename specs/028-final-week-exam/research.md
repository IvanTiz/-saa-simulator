# Research: Esame della settimana finale (spec 028)

Analisi del codice al commit `f96246b` (`public/app.js`, `public/sw.js`, `public/index.html`). Nessuna ricerca esterna: la funzione usa solo banca e progressi esistenti (A5).

## R1 — Dove sta la composizione

- **Decision**: un modulo ES nuovo e puro, `public/final.js`, che esporta `composeFinal(input)` → lista di `{id, src}` e le costanti delle quote. Nessun accesso a DOM o `localStorage`: `app.js` gli passa banca, stato per domanda (`saa_q`), lista di ripasso (`saa_wrong`), statistiche per argomento (`saa_topic`) e la funzione di caso (`rnd`).
- **Rationale**: SC-002 chiede 100 composizioni su progressi diversi; con una funzione pura si provano in Node in un secondo (`tests/final_unit.mjs`, come `labs_unit.mjs`), con `rnd` deterministico. `app.js` ha già 580 righe dense.
- **Alternatives**: funzione dentro `app.js` provata solo con Playwright (`page.evaluate`): lenta per 100 casi e non esportabile da un modulo che parte da solo con il DOM.

## R2 — Algoritmo per dominio (FR-003, FR-004, FR-005)

Per ogni dominio `d` con quota `M = MIX[d]` (20/17/15/13), sulle domande della banca di quel dominio:

1. **ripasso** — id della lista di ripasso esistenti nel dominio, ordinati per proporzione di giuste `c/n` crescente (stato assente o `n=0` → 0, cioè prima), a parità casuale. Tetto `round(0.4·M)` = 8/7/6/5 (26 in tutto = 40% di 65, quindi SC-001 è soddisfatto con ≥ 26 domande in ripasso ben distribuite).
2. **punti deboli** — domande non già scelte di un argomento debole o di un task debole, prima le meno viste, a parità casuale. Tetto `round(0.3·M)` + i posti lasciati liberi dal ripasso.
3. **mai viste** — `saa_q[id].n` assente o 0 e non in ripasso, casuali. Tetto: tutti i posti rimasti.
4. **altre** — le restanti, prima le meno viste (stesso criterio di `fresh()`), per riempire quel che manca.

I posti non usati scorrono sempre alla fonte successiva; il dominio ha sempre `M` domande (ogni dominio ha ≥ 150 domande). Una domanda entra una volta sola, con la fonte di priorità più alta in cui è stata scelta. Le domande in ripasso oltre il tetto possono rientrare come "punti deboli" se il loro argomento o task è debole: restano comunque domande utili.

- **Arrotondamento**: `Math.round` (non `floor`) per arrivare a 26 domande di ripasso: con `floor` sarebbero 25 (8/6/6/5).
- **Ordine finale**: tutte le 65 mescolate (FR-006).

## R3 — "Punti deboli" (A2)

- **Decision**: argomento debole = `saa_topic[t]` con `n ≥ 10` e `c/n < 0.7`; task debole = `taskStats(saa_q)[task]` con `n ≥ 10` e `c/n < 0.7` (stessa regola di `weakTask()`, ma tutti i task, non solo il peggiore). Una domanda è "debole" se il suo argomento **o** il suo task lo è.
- **Rationale**: le stesse soglie che l'app mostra già nelle statistiche, così ciò che l'utente vede rosso è ciò che l'esame finale propone.
- **Alternatives**: solo argomenti (ignora la spec 026); soglia per domanda (troppo rumorosa con 1–2 risposte).

## R4 — Stato in corso e fonte per domanda (FR-011, FR-012, FR-014)

- **Decision**: `S.kind = "final"`, stessa `mode: "exam"` e `dur = EXAM_MS`. In `saa_exam` si aggiunge `k: "final"` e, per ogni item, `s` (fonte: `"r"`, `"w"`, `"u"`, `"o"`). `loadExam()` accetta `s` solo se assente o in quell'insieme; `build()` lo ricopia.
- **Rationale**: `saa_exam` non è in `PDEF`, quindi non è esportato né sincronizzato: FR-014 è rispettato senza toccare `parseProg()` o `format`. Un `saa_exam` vecchio (senza `s`) resta valido.
- Tutto ciò che vale per `mode === "exam"` (timer, revisione, blocco di lezioni e glossario, `track()` alla consegna) vale già per il finale senza modifiche (FR-002, FR-009).

## R5 — Storico e pannello "Pronto all'esame?" (FR-008, A3)

- **Decision**: voce di storico con `m: "Finale"`. In `ready()` le medie "ultimi 3 esami", "ultime 3 simulazioni" e il calcolo dell'ultimo esame (`lastEx`, per "un esame ogni 2 giorni") accettano `"Esame"` o `"Finale"`. Lo storico vecchio non cambia.
- Etichette: `#sub` "· esame finale"; scheda di ripresa "Esame finale in corso" / "Riprendi esame finale".

## R6 — Piano del giorno ed evidenza (FR-010, A6)

- **Decision**: con data impostata e `0 ≤ left ≤ 7`:
  - il pulsante `goFinal` prende la classe `pri` e `goExam` la perde (una sola azione primaria);
  - nel piano la voce d'esame è "Esame finale (65 domande mirate)" con azione `final`, **anche negli ultimi 2 giorni**.
- **Aggiornamento del 16/12/2026** (decisione dell'utente, spec FR-010 e FR-015): il piano propone **sempre** una voce d'esame (Esame finale da 0 a 7 giorni, esame completo prima, anche nel percorso ultra quando l'ultimo esame è recente) e non propone più argomenti (lezione, pratica su argomento o task, laboratorio). La prima versione di questa decisione, che lasciava i giorni 0–2 senza esami come la spec 025, è superata.
- **Alternatives**: giorni 0–2 senza esami (prima versione, scartata dall'utente).

## R7 — Risultato per fonte (FR-007, SC-004)

- **Decision**: nuovo blocco `#srcs` nella vista risultato, subito dopo `#bars`, visibile solo per `kind === "final"`: una riga a barra per fonte presente (stesso stile `.bar` dei domini), "Ripasso 18/24 · 75%". Se tutte le 65 sono "mai viste", una nota "Tutte mai viste: nessun progresso da cui partire" (edge case utente nuovo).
- Nomi delle fonti in italiano: Ripasso, Punti deboli, Mai viste, Altre.

## R8 — Service worker e test

- `final.js` in `SHELL`, `VERSION` → `saa-v9` (file nuovo offline, regola di `CLAUDE.md`); `pwa_test.py` controlla la lista.
- Test nuovi: `tests/final_unit.mjs` (Node, 100 composizioni con `rnd` a seme) e `tests/final_test.py` (Playwright: avvio, quote, ripresa, risultato per fonte, storico, evidenza a 5 e 20 giorni, 360 px nei due temi).

## R9 — Scheda Domini (FR-016, US4, 16/12/2026)

- **Decision**: nel pannello "Pronto all'esame?", dopo il piano, una lista `#rdDom` con i 4 domini. Per ogni dominio, da `saa_q`: % di domande viste (`viste / domande del dominio`) e % di giuste (`Σc / Σn` sulle domande viste). Spuntato se viste ≥ 80% e giuste ≥ 75% (`DOM_PASS` in `public/app.js`); la spunta si ricalcola a ogni apertura, quindi sparisce se i risultati scendono. Tocco → pratica mirata sul dominio (`data-act="dom:N"`).
- **Rationale**: 75% lascia margine sulla soglia d'esame (720 ≈ 69% sulla stima lineare, spec 020); 80% di copertura è lo stesso obiettivo "Banca vista" del pannello. Nessuna chiave nuova (FR-014).
- **Alternatives**: spunta manuale (dipende dalla memoria dell'utente, non dai risultati); spunta per argomento (22 voci, troppo lunga sul telefono e contraria alla richiesta di non proporre argomenti).
