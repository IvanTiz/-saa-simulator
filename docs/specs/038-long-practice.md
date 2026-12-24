# 038 — Opzioni lunghe in tutta la pratica (24/12/2026)

## Perché
Con la spec 037 solo 65 domande avevano opzioni lunghe come all'esame. L'utente si allena soprattutto con la pratica e vuole lo stesso formato anche lì.

## Cosa cambia
- **668 domande** con opzioni riscritte in due o tre passaggi (circa 28 parole), in inglese (`bank.json`) e in italiano (`tr.o` in `public/study/`). Con le precedenti sono **753 su 770** con almeno 20 parole in media.
- Invariati: risposta giusta, ordine delle opzioni, testo della domanda, dominio e argomento. I distrattori restano gli stessi servizi, coerenti con i motivi della mini-lezione e della spiegazione di studio.
- **17 domande restano corte per natura** (nomi di principi Well-Architected, numeri, stati di un allarme): `q-0011`, `q-0036`, `q-0066`, `q-0084`, `q-0095`, `q-0123`, `q-0124`, `q-0150`, `q-0161`, `q-0162`, `q-0183`, `q-0195`, `q-0211`, `q-0246`, `q-0247`, `q-0249`, `q-0262`.
- "Esame con testi lunghi" e il filtro della pratica pescano ora da 753 domande, perché `isLong` si calcola dalle opzioni.
- **Font non bloccanti:** il foglio di Google Fonts in `index.html` si carica con `media="print"` e `onload`. Prima, se la rete non rispondeva, l'app restava ferma ad aspettarlo.
- `tools/learn_check.py`: espressioni regolari in cache, `validate.py` passa da 51 a circa 2 secondi.

## Regole per le domande nuove
Opzioni di 20–36 parole in due o tre passaggi, tutte con lo stesso livello di dettaglio (vedi `docs/QUESTION-GUIDE.md`). La giusta è la più lunga nel 25% della banca (atteso 15–30%).

## Verifica
`validate.py` senza WARN, `compare_bank.py main` OK, mini-lezioni e spiegazioni rilette e marcate, suite Playwright e Node.
