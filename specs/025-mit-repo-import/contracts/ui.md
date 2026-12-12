# Contratto dell'interfaccia — Spec 025

## Pannello "Pronto all'esame?" (home)
- Riga del percorso: "Percorso: completo / fast / ultra-fast / ripasso leggero / giorno dell'esame" sotto il conto alla rovescia.
- Obiettivi: i 4 esistenti + "85% nelle ultime 3 simulazioni" (valore: media % o "x/3").
- **Oggi**: tre gruppi "Mattina", "Pomeriggio", "Sera"; ogni voce è un pulsante (≥ 44 px) che avvia la modalità (`data-act`: `lesson:<topic>`, `prac:<topic>`, `lab:<id>`, `wrong`, `fc`, `gl`, `exam`, `sprint`) e mostra lo stato (✓ / ○) come oggi. Nel percorso `light` e `day` niente argomenti nuovi.
- **Checklist** del periodo (solo da 14 giorni all'esame): elenco di caselle (`role="checkbox"`, ≥ 44 px), stato salvato in `saa_check`.
- Senza data: come oggi (campo data e "Salva data").

## Laboratori (atlante)
- Voce "Laboratori" nella barra di salto; sezione `#t-labs` con 9 schede (titolo, argomento, pulsante "Apri").
- Un laboratorio si apre nel pannello sovrapposto (spec 023): input (select / numeri / testo breve, ≥ 44 px), pulsante "Calcola", risultato con i passaggi numerati, regola d'esame, fonti, provenienza, "Pratica su questo argomento".
- Nelle schede degli argomenti collegati: pulsante "Laboratorio: <titolo>".
- Mai raggiungibili durante esame/Sprint in corso.

## Glossario
- Quarta sotto-scheda "Pattern": elenco per gruppo, ogni pattern con requisito, architettura, servizi (pulsanti verso le schede), trappola, confronti, fonti, provenienza; ricerca e filtro argomento valgono anche qui; export Markdown con sezione "## Pattern d'esame".

## Correzione e flashcard
- Domande con `origin`: riga "Adattata da: repository open SAA-C03 (MIT)" sotto le fonti, con link ai crediti.
- Carte con `origin`: stessa riga sotto la fonte sul retro.

## Crediti
- Link "Crediti e licenze" nella nota in fondo alla home → `credits.txt`.
