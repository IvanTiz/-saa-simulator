# Feature Specification: Percorso per domini

**Feature Branch**: `feature/domain-path`

**Created**: 2026-12-19

**Status**: Done

**Input**: richiesta dell'utente del 19/12/2026: «analizza la sezione Pronto all'esame: ad oggi la uso poco e non è ben collegata. Dividiamola in domini e non darmi scadenza oggi ma una progressiva da completare entro una data. Usa tutto il materiale (slide, domande ed esame) per essere sicuro che, finito tutto il percorso, passo l'esame».

## Analisi del pannello prima della modifica

- Tre blocchi scollegati: 5 obiettivi globali, un piano «Oggi» in tre fasce (mattina, pomeriggio, sera) e la scheda «Domini» (spec 028) che si spuntava da sola.
- Il piano era giornaliero: ogni giorno un obiettivo nuovo, nessun senso di avanzamento verso una meta.
- Il materiale di studio (pagine della dispensa, lezioni per argomento, pattern d'esame, laboratori) non compariva: il pannello guardava solo domande ed esami, e non registrava cosa era già stato studiato.

## Scelte dell'utente (19/12/2026)

- **Data di fine percorso** scelta dall'utente, indipendente dalla data dell'esame.
- **Ordine dei domini** fisso, 1 → 4, come i pesi ufficiali (30/26/24/20%).
- **Spunta manuale** per slide, lezioni e pattern.

## User Story

L'utente apre la home. In **Pronto all'esame?** imposta la data dell'esame e la data di fine percorso («Completa i 4 domini entro»). Il percorso mostra 4 tappe, una per dominio, ognuna con la propria data di fine, calcolata in proporzione alle domande del dominio fra il giorno di inizio e la data di fine. La tappa in corso è aperta. Dentro ci sono i passi in ordine:

1. per ogni argomento del dominio, **Slide** (modulo e pagine della dispensa) e **Lezione** (la lezione per argomento, si apre nel pannello), da spuntare a mano;
2. **Pattern d'esame del dominio**, da aprire e spuntare a mano una volta riletti; sotto, i **laboratori** degli argomenti del dominio (non contano per l'avanzamento);
3. **Domande**: almeno l'80% del dominio viste e il 75% giuste (soglie `DOM_PASS` della spec 028), automatico;
4. **Errori del dominio**: al massimo 5 in lista, automatico; il pulsante avvia il ripasso dei soli errori del dominio;
5. **Verifica di dominio**: 30 domande del dominio in 60 minuti (2 minuti a domanda, come all'esame), superata con almeno il 75%; vale l'ultima verifica.

Ogni tappa dice quanti passi sono fatti, la data di fine e lo stato: «Completato», «In linea · mancano N giorni» o «In ritardo di N giorni». Nessuna scadenza giornaliera. Il pulsante **Continua** porta al primo passo non fatto del primo dominio non completato.

Dopo i domini c'è la **Fase finale** fino all'esame: i 5 obiettivi di preparazione (spec 020 e 025), l'esame completo (l'Esame finale nell'ultima settimana, spec 028) e la checklist del periodo. Il verdetto conta 9 obiettivi: 4 domini e 5 obiettivi finali.

## Requisiti

- **FR-001** Nuova chiave `saa_path` = `{end, start, done, v}`: `end` data di fine percorso (`YYYY-MM-DD` o `""`), `start` giorno del primo salvataggio della data di fine, `done` spunte `{"s:<topic>":true, "l:<topic>":true, "p:<dominio>":true}`, `v` ultima verifica per dominio in percentuale `{"1": 80}`. È in `PDEF`: si esporta, si importa e va nel gist; un file senza `saa_path` resta valido, uno con valori non validi viene rifiutato.
- **FR-002** Un argomento appartiene al dominio in cui ha più domande (a parità, il dominio più basso); l'ordine degli argomenti è quello di `topics.json` (moduli della dispensa). Un pattern appartiene al dominio delle domande che lo citano (maggioranza); un pattern non citato va per gruppo (security 1, resilience 2, performance/data/networking 3, cost 4). Tutto si calcola dai dati, senza campi nuovi.
- **FR-003** Date di fine delle tappe: `start + round((end − start) × domande cumulative fino al dominio / domande totali)`. La data di fine va salvata uguale o dopo oggi; se cade dopo l'esame compare un avviso. Cambiarla non sposta `start`.
- **FR-004** La verifica di dominio è un tipo di prova a tempo (`kind: "dom"`), si riprende dopo una ricarica come esame e sprint, va nello storico come «Verifica N» e salva il risultato in `saa_path.v`. Non conta come esame completo né come simulazione dell'obiettivo dell'85%.
- **FR-005** Il piano «Oggi» (mattina, pomeriggio, sera) e la scheda «Domini» sono tolti: li sostituiscono il percorso e la fase finale.
- **FR-006** Area di tocco ≥ 44 px, nessuno scroll orizzontale a 360 px, temi chiaro e scuro.

## Criteri di successo

- `tests/path_test.py` OK: data di fine salvata in `saa_path`, data passata rifiutata, 4 tappe con date crescenti e l'ultima uguale alla fine, tappa in corso aperta, spunte di slide, lezioni e pattern salvate e mantenute dopo una ricarica, lezione e pattern aperti nel pannello, passi automatici da uno stato simulato, stato «In ritardo», Continua sul primo passo aperto, verifica di 30 domande del dominio con il risultato in `saa_path.v` e nello storico, ripasso degli errori del solo dominio, 44 px, 360 px, due temi.
- `ready_test.py`, `plan_test.py`, `final_test.py` e `progress_test.py` aggiornati; tutta la suite OK.
