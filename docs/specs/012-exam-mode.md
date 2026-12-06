# Spec 012 — Modalità esame reale

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/exam-mode`) |
| Data | 2026-12-06 |
| Backlog | SPEC.md §6, Fase 2 |
| Dipende da | spec 001 (id stabili), spec 008 (PWA), spec 009 (esporta/importa) |

## 1. Problema
L'esame completo funziona, ma si discosta dall'esame reale in punti che contano per allenarsi:
- durante l'esame ogni domanda mostra il dominio, che è un indizio sulla risposta;
- alla consegna c'è solo un messaggio di conferma, mentre l'esame reale ha una pagina di revisione con le domande senza risposta e quelle segnate;
- sul telefono, se il browser ricarica la pagina (app in background, chiamata, batteria), l'esame in corso si perde;
- "Esci senza salvare" chiude l'esame al primo tocco, senza conferma.

## 2. Obiettivi
1. In modalità esame la domanda non mostra né dominio né argomento; resta solo "Choose two" per le domande a risposta multipla, come all'esame.
2. Pagina di revisione prima della consegna: elenco di tutte le 65 domande con lo stato (risposta data, senza risposta, segnata), filtri "Tutte / Senza risposta / Segnate", salto diretto a una domanda e pulsante "Torna alla revisione". Si apre con "Consegna" o con "Revisione →" sull'ultima domanda. La consegna chiede conferma e ricorda che le risposte non si possono più cambiare.
3. L'esame in corso si salva nel browser (`saa_exam`) a ogni risposta, segnalazione o cambio di domanda. In home compare "Esame in corso" con risposte date e minuti rimasti, e i pulsanti "Riprendi esame" e "Abbandona". Il timer usa l'ora di fine salvata, quindi continua anche ad app chiusa; se il tempo è scaduto, "Vedi risultato" consegna l'esame. Un nuovo esame non si avvia finché quello in corso non è ripreso o abbandonato.
4. "Esci senza salvare" in modalità esame chiede conferma.
5. Il risultato dell'esame mostra il tempo usato.

## 3. Non obiettivi
- Nessun cambiamento a pratica e ripasso errori, salvo che non mostrano la pagina di revisione.
- `saa_exam` non entra nel file di esporta/importa progressi: un esame a metà resta sul dispositivo dove è iniziato.
- Nessun cambiamento al calcolo del punteggio (stima lineare, soglia 720).

## 4. Dati
`saa_exam` = `{v:1, end, cur, items:[{id, o, sel, f}]}`: id stabili delle domande, ordine delle opzioni, risposte scelte, segnalazione. Al caricamento il valore viene scartato se una domanda non esiste più nella banca o se i dati non sono coerenti. Viene cancellato alla consegna e all'abbandono.

## 5. Criteri di accettazione
- [x] Nuovo `tests/exam_test.py` (telefono 390 px, tema chiaro e scuro): nessun dominio visibile durante l'esame; pagina di revisione con conteggi e filtri corretti; salto a una domanda e ritorno; ricaricamento della pagina a metà esame con ripresa di risposte, segnalazioni e timer; abbandono con conferma; consegna con conferma e tempo usato nel risultato; nessuno scroll orizzontale a 360 px; pulsanti alti almeno 44 px.
- [x] Smoke, migration, PWA e progress test → OK.
