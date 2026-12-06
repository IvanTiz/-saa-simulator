# Spec 015 — Separare il codice dell'app

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/split-code`) |
| Data | 2026-12-06 |
| Backlog | SPEC.md §6, Fase 2 |
| Dipende da | spec 008 (PWA) |

## 1. Problema
`public/index.html` conteneva tutto: 6 blocchi `<style>` sparsi tra le schermate e uno script di circa 290 righe con logica, schemi SVG ed eventi. Ogni modifica toccava lo stesso file e le differenze in git erano difficili da leggere.

## 2. Scelta
Divisione in file, **senza build** (come prima: nessuna dipendenza, si pubblica `public/` così com'è):

| File | Contenuto |
|---|---|
| `index.html` | solo HTML (≈105 righe) |
| `styles.css` | i 6 blocchi CSS, nello stesso ordine, con un titolo di sezione per schermata |
| `app.js` | la logica, caricata come modulo ES (`<script type="module">`) |
| `diagrams.js` | il kit degli schemi e l'oggetto `DG`; esporta `diag()` |

- Il modulo ES sostituisce il blocco `{ … }` che isolava le variabili: lo scope del modulo fa lo stesso e permette `import`. I moduli sono differiti, quindi il DOM è pronto come con lo script in fondo al `body`. Supporto: tutti i browser con service worker (iOS ≥ 11).
- Vite + TypeScript scartati per ora: aggiungerebbero un passo di build al workflow di GitHub Pages a poche settimane dall'esame.
- Il codice è stato spostato senza modifiche, a parte `export` su `diag` e l'`import` in `app.js`.

## 3. Service worker
`SHELL` in `sw.js` include `styles.css`, `app.js` e `diagrams.js`; `VERSION` passa a `saa-v2`, così la nuova installazione mette in cache i file nuovi e cancella la cache `saa-v1`. Chi ha la vecchia versione offline continua a usare il vecchio `index.html` (tutto inline) finché non torna online.

## 4. Criteri di accettazione
- [x] Smoke, migration, PWA, progress ed exam test → OK.
- [x] `pwa_test.py` verifica anche che `index.html`, `styles.css`, `app.js` e `diagrams.js` siano nella cache offline.
- [x] Atlante a 360 px, tema chiaro e scuro: 16 schemi disegnati, nessuno scroll orizzontale, nessun errore in console.
