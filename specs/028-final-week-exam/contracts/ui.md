# Contratti: Esame della settimana finale (spec 028)

## 1. Modulo `public/final.js`

```text
export const SRC = {r: "Ripasso", w: "Punti deboli", u: "Mai viste", o: "Altre"};
export const CAP = {r: 0.4, w: 0.3};
export function composeFinal({bank, qs, wrong, topics, mix, rnd = Math.random}) → [{id, src}]
```

- `bank`: array di `{id, domain, topic, task}`; `qs`: oggetto `saa_q`; `wrong`: array di id; `topics`: oggetto `saa_topic`; `mix`: `{1:20, 2:17, 3:15, 4:13}`.
- Restituisce `sum(mix)` elementi distinti, già mescolati, con le quote per dominio rispettate (research R2).
- Funzione pura: stesso input e stessa sequenza di `rnd` → stesso output.

## 2. Home (`index.html`, scheda "Esame completo")

- Nuovo pulsante `#goFinal` "Esame finale", nella stessa `.row` di `#goExam` e `#goSprint`, disabilitato finché la banca non è caricata.
- Una riga di descrizione nella scheda: "Esame finale: 65 domande a tempo, prima i tuoi errori e i dubbi, poi i punti deboli e le domande mai viste."
- Evidenza (classe `pri`): su `#goFinal` se la data d'esame è fra 0 e 7 giorni, altrimenti su `#goExam`.
- Target ≥ 44 px, nessuno scroll orizzontale a 360 px (la `.row` va a capo).

## 3. Durante l'esame

- Identico all'esame completo; sottotitolo `#sub` "· esame finale". Nessuna indicazione della fonte (FR-006).
- Con un esame o sprint in corso, `#goFinal` mostra la scheda di ripresa con il messaggio di oggi (FR-011).
- Scheda di ripresa: titolo "Esame finale in corso", pulsante "Riprendi esame finale".

## 4. Risultato

- Nuovo contenitore `#srcs` dopo `#bars`, vuoto e nascosto fuori dal finale.
- Titolo "Da dove venivano le domande"; una barra per fonte presente, in ordine r, w, u, o: etichetta `SRC[x]`, valore `giuste/totale · %`. La somma dei totali è 65.
- Se tutte le domande sono "mai viste": nota "Tutte mai viste: nessun progresso da cui partire."

## 5. Piano del giorno (`#rdPlan`)

- Con `0 ≤ left ≤ 7` (ultimi 2 giorni compresi) la voce d'esame è `"Esame finale (65 domande mirate)"` con `data-act="final"`; stato ✓ se un "Esame" o "Finale" è stato fatto oggi o ieri.
- Con `left > 7` o senza data: la voce d'esame è l'esame completo (`data-act="exam"`). Una voce d'esame c'è sempre (FR-015).
- Nessuna voce per argomento: niente `lesson:`, `task:`, `lab:` né `prac:<argomento>` (resta solo `prac:` "Rispondi a N domande").

## 6. Storico e prontezza

- Storico: `m: "Finale"`; dove lo storico è mostrato, l'etichetta è quella.
- `ready()`: "Media degli ultimi 3 esami", "ultime 3 simulazioni" e l'ultimo esame del piano contano anche "Finale".

## 7. Scheda Domini (`#rdDom`, US4)

- Titolo "Domini", nel pannello "Pronto all'esame?" dopo il piano, sempre visibile (con o senza data).
- Quattro righe nello stile `.ck`: `<N> · <nome del dominio in inglese>`, valore `<giuste>% · <viste>% viste` (`–` se nessuna risposta), icona ✓ / ○.
- ✓ quando viste ≥ 80% e giuste ≥ 75% (research R9); bottone `data-act="dom:N"` alto ≥ 44 px che avvia la pratica mirata su quel dominio (altri filtri azzerati).
- Nota sotto la lista con le due soglie.
