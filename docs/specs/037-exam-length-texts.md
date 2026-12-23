# 037 — Testi lunghi come all'esame (23/12/2026)

## Perché
L'utente vuole abituarsi alla lunghezza dei testi e al tipo di opzioni dell'esame. I testi delle domande erano già vicini (60 parole in media), le opzioni no: 11 parole contro le circa 17 degli esempi ufficiali AWS e le quasi 30 degli esempi indicati dall'utente.

## Cosa cambia
- **65 domande** con opzioni riscritte in due o tre passaggi (22–36 parole, media 28), in inglese e in italiano. Risposta giusta, ordine, dominio e argomento invariati; i distrattori restano gli stessi servizi, con dettagli plausibili.
- **Esame con testi lunghi** (`goLong`): 65 domande con i pesi ufficiali e 130 minuti, scelte solo tra quelle con opzioni di almeno 20 parole in media (`isLong` in `app.js`). Si salva, si riprende e finisce nello storico come l'esame completo.
- **Pratica mirata → Tipo → "Testi lunghi, come all'esame"**.
- La domanda finale sta in un paragrafo a sé (`askHTML`), per tutta la banca. Il testo in `bank.json` non cambia.

## Materiale di terzi
Gli esempi indicati dall'utente sono serviti solo per misurare lunghezza e struttura: nessun testo, scenario o opzione copiato o riadattato.

## Test
`tests/long_test.py`.
