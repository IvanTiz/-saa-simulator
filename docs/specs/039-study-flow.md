# 039 — Flusso di pratica e "Il mio schema" (24/12/2026)

> "Il mio schema" è stato sostituito dalla mappa della spec 040; restano valide le parti su pratica e file `.txt`.

## Perché
La review dell'interfaccia ha trovato cinque ostacoli nella pratica. L'utente vuole inoltre che ogni domanda sbagliata alimenti il suo schema mentale per il ripasso finale, tenuto in un file `.txt` sul PC.

## Pratica
- Dominio e argomento restano nascosti fino a "Verifica" (prima erano un indizio che all'esame non c'è).
- Dopo "Verifica" lo schermo va alla spiegazione.
- Un solo pulsante principale: **Salta** (nessuna scelta) → **Verifica** → **Avanti**; alla fine **Domande saltate** o **Termina**.
- La pratica interrotta si riprende dalla home (`saa_prac`, locale, non esportata). Le risposte verificate non vengono contate due volte. Una pratica nuova sostituisce quella salvata.
- "Ripassa errori" lavora a gruppi di 20; nel risultato c'è il gruppo successivo.

## Il mio schema
- `saa_note = {id: {t, d}}`: `t` testo dell'utente (vuoto = proposta), al massimo 1500 caratteri; `d` giorno dell'ultimo errore. Esportata, importata e sincronizzata; i file più vecchi partono dagli errori in lista.
- Una domanda sbagliata o non sicura entra da sola; le altre con "+ Aggiungi al mio schema". La voce non esce quando la domanda lascia gli errori.
- Proposta: requisito → servizio → albero decisionale → regola d'esame, da `learn.json` e `study/schema.json` (generato da `tools/study_check.py --index`, controllato da `validate.py`).
- Glossario: scheda "Il mio schema" (per argomento, voce chiusa per ripetere a mente) e filtro "Dai miei errori" su Schede, Sintesi e Pattern, con il numero di errori per servizio.
- File `.txt`: scarica, copia, oppure collega (File System Access API, solo Chrome ed Edge sul computer). L'app riscrive solo la sezione tra i due marcatori `===== … =====`; il resto del file resta identico. Rifiuta un file non UTF-8 o con marcatori incompleti.

## Verifica
`tests/flow_test.py`, più l'intera suite.
