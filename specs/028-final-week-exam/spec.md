# Feature Specification: Esame della settimana finale

**Feature Branch**: `feature/final-week-exam`

**Created**: 2026-12-14

**Status**: Draft

**Input**: User description: "Esame della settimana finale: un esame misto di 65 domande, a tempo come l'esame vero, composto dalle domande più utili per l'ultima settimana prima dell'esame SAA-C03: errori ancora da correggere, domande segnate "Non sono sicuro", domande degli argomenti e dei task statement più deboli, e domande mai viste, rispettando i pesi dei domini della guida d'esame. Pensato per il telefono, interfaccia in italiano."

## Contesto

L'esame dell'utente è a **fine dicembre 2026**: mancano circa due settimane. Oggi l'app offre:
- **Esame completo**: 65 domande con i pesi dei domini (20/17/15/13 domande, cioè 30/26/24/20%), prima quelle meno viste; timer di 130 minuti, revisione, ripresa dopo la chiusura.
- **Sprint**: 10 domande in 20 minuti.
- **Ripasso errori**: la lista di ripasso contiene sia le risposte sbagliate sia quelle giuste date con "Non sono sicuro"; una domanda esce dopo 2 risposte giuste e sicure in giorni diversi (spec 018).
- **Statistiche** per argomento, tipo di domanda e task statement della guida, con soglia di debolezza al 70%; data d'esame e piano del giorno (spec 020, 025).

Manca una modalità che, nei giorni finali, metta insieme in **un'unica simulazione realistica** le domande da cui l'utente impara di più. L'esame completo sceglie solo per "meno viste" e ignora errori e punti deboli; il ripasso errori non ha tempo, non ha pesi e non somiglia all'esame.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Fare l'esame finale mirato (Priority: P1)

Nell'ultima settimana l'utente apre l'app dal telefono e avvia l'**Esame finale**. Riceve 65 domande con i pesi dei domini dell'esame vero, scelte prima di tutto fra quelle della sua lista di ripasso (errori e "Non sono sicuro"), poi fra quelle degli argomenti e dei task in cui va peggio, poi fra quelle mai viste. Lo svolge come l'esame completo: timer di 130 minuti, domande da segnare, revisione, consegna, correzione con spiegazioni.

**Why this priority**: è il cuore della funzione; da solo dà valore, perché sostituisce la scelta manuale fra ripasso errori, pratica mirata ed esame completo.

**Independent Test**: con progressi simulati (alcuni errori, un argomento sotto il 70%, domande mai viste), avviare l'Esame finale e verificare composizione per dominio, provenienza delle domande, timer e consegna.

**Acceptance Scenarios**:

1. **Given** una lista di ripasso con 30 domande e progressi salvati, **When** l'utente avvia l'Esame finale, **Then** riceve 65 domande distinte, 20/17/15/13 per dominio 1/2/3/4, con timer di 130 minuti.
2. **Given** una lista di ripasso con domande di tutti i domini, **When** si compone l'esame, **Then** in ogni dominio le domande della lista di ripasso hanno la precedenza, fino alla loro quota (vedi FR-004).
3. **Given** un argomento o task sotto il 70% di risposte giuste, **When** si compone l'esame, **Then** le sue domande hanno la precedenza sulle altre domande non in ripasso.
4. **Given** un esame finale in corso, **When** l'utente chiude e riapre l'app, **Then** l'esame riprende da dove era, con il tempo che è continuato a scorrere, come l'esame completo.
5. **Given** un altro esame o sprint in corso, **When** l'utente prova ad avviare l'Esame finale, **Then** l'app chiede di riprendere o abbandonare quello in corso, come oggi.

---

### User Story 2 - Capire cosa è migliorato dopo la consegna (Priority: P2)

Dopo la consegna, oltre a punteggio scalato, esito e correzione, l'utente vede **quante domande venivano da ciascuna fonte** (ripasso, punti deboli, mai viste, altre) e **quante ne ha azzeccate per fonte**, così capisce se gli errori vecchi sono stati recuperati.

**Why this priority**: rende visibile il valore dell'esame mirato, ma l'esame funziona anche senza.

**Independent Test**: consegnare un Esame finale con risposte note e verificare i conteggi per fonte nel risultato.

**Acceptance Scenarios**:

1. **Given** un Esame finale consegnato, **When** si apre il risultato, **Then** compare una riga per fonte con "giuste/totale" e la somma dei totali è 65.
2. **Given** un Esame finale consegnato, **When** si guarda lo storico, **Then** il tentativo compare con l'etichetta "Finale", distinto da "Esame" e "Sprint".
3. **Given** domande della lista di ripasso risposte bene e senza dubbio, **When** l'esame è consegnato, **Then** la lista di ripasso si aggiorna con le regole attuali (spec 018), come per l'esame completo.

---

### User Story 3 - Trovarlo al momento giusto (Priority: P3)

Quando la data d'esame è impostata e mancano **7 giorni o meno**, il piano del giorno propone l'Esame finale al posto dell'esame completo e la scheda dell'esame lo mette in evidenza. Fuori da quel periodo l'Esame finale resta disponibile, ma senza evidenza.

**Why this priority**: comodità; senza questa storia l'utente può comunque avviare l'esame dalla home.

**Independent Test**: impostare la data d'esame a 5 giorni da oggi e verificare la voce nel piano del giorno; a 20 giorni la voce non c'è.

**Acceptance Scenarios**:

1. **Given** la data d'esame fra 5 giorni, **When** l'utente apre la home, **Then** il piano del giorno propone "Esame finale" e il pulsante è in evidenza.
2. **Given** nessuna data d'esame o una data fra più di 7 giorni, **When** l'utente apre la home, **Then** il pulsante Esame finale c'è ma non è in evidenza e il piano non lo propone.

---

### User Story 4 - Domini da spuntare al posto degli argomenti proposti (Priority: P2, aggiunta il 2026-12-16)

Su richiesta dell'utente il piano del giorno **non propone più argomenti** (lezione, pratica su argomento o task, laboratorio) e **propone sempre un esame**: l'Esame finale nei 7 giorni prima dell'esame (anche negli ultimi 2), l'esame completo prima. Al posto degli argomenti, il pannello "Pronto all'esame?" ha una scheda **Domini**: i 4 domini dell'esame che si spuntano da soli man mano che l'utente li supera.

**Independent Test**: con tutte le domande del dominio 4 viste e il 90% di risposte giuste, solo il dominio 4 è spuntato; toccare un dominio avvia la pratica su quel dominio.

**Acceptance Scenarios**:

1. **Given** qualunque data d'esame (o nessuna), **When** si apre la home, **Then** il piano non contiene lezioni, pratica su argomento o task, né laboratori, e contiene una voce d'esame.
2. **Given** la data d'esame fra 0 e 7 giorni (anche 1), **When** si apre la home, **Then** la voce d'esame è "Esame finale".
3. **Given** un dominio con almeno l'80% delle domande viste e almeno il 75% di risposte giuste, **When** si apre la home, **Then** il dominio è spuntato nella scheda Domini; se i risultati scendono sotto le soglie, la spunta sparisce.

### Edge Cases

- **Nessun progresso** (utente nuovo): lista di ripasso vuota e nessun argomento debole; l'esame si compone di domande mai viste, e il risultato lo dice ("tutte mai viste").
- **Lista di ripasso più grande della quota**: si prendono prima le domande in ripasso con la proporzione di risposte giuste più bassa (FR-005; l'app non registra da quando una domanda è in ripasso), le altre restano per il prossimo esame finale.
- **Un dominio con poche domande disponibili per una fonte**: i posti mancanti passano alla fonte successiva dello stesso dominio; il dominio ha sempre la sua quota (la banca ha centinaia di domande per dominio).
- **Domanda in più fonti** (in ripasso e di un argomento debole): conta una volta sola, nella fonte con priorità più alta.
- **Domande cancellate** o id sconosciuti nella lista di ripasso: ignorati, come oggi.
- **Esame finale ripetuto lo stesso giorno**: l'esame successivo riflette le risposte del precedente (le domande recuperate scendono di priorità solo secondo le regole della lista di ripasso).
- **Schermo di 360 px**: nessuno scroll orizzontale; pulsanti di almeno 44 px.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: La home DEVE offrire un'azione "Esame finale" accanto a "Inizia esame" e "Sprint", con una breve descrizione in italiano di come sono scelte le domande.
- **FR-002**: L'Esame finale DEVE avere 65 domande distinte con le stesse quote per dominio dell'esame completo (20/17/15/13) e gli stessi tempi, comportamenti e regole dell'esame completo: timer di 130 minuti, segnalazione, revisione, consegna, punteggio scalato, ripresa dopo la chiusura, nessuna lezione o glossario prima della consegna.
- **FR-003**: In ogni dominio le domande DEVONO essere scelte da queste fonti, in ordine di priorità: (1) **ripasso**: domande nella lista di ripasso (errori e "Non sono sicuro"); (2) **punti deboli**: domande di argomenti o task statement con almeno 10 risposte e meno del 70% di risposte giuste, non già scelte; (3) **mai viste**: domande mai risposte; (4) **altre**: le meno viste fra le restanti.
- **FR-004**: Ogni fonte DEVE avere una quota massima per dominio, per non trasformare l'esame in solo ripasso: ripasso fino al 40% della quota del dominio, punti deboli fino al 30%, mai viste il resto; i posti che una fonte non riempie passano alla fonte successiva, e le "altre" riempiono quelli rimasti.
- **FR-005**: Dentro la fonte ripasso DEVONO avere la precedenza le domande con la proporzione di risposte giuste più bassa; a parità, l'ordine è casuale. Dentro le altre fonti l'ordine è casuale fra domande ugualmente viste, prima le meno viste.
- **FR-006**: L'ordine delle domande presentate DEVE essere mescolato, in modo che la fonte non si capisca dalla posizione; durante l'esame la fonte di una domanda NON DEVE essere visibile.
- **FR-007**: Il risultato DEVE mostrare, per ciascuna fonte presente, il numero di domande e le risposte giuste ("Ripasso 18/24", ecc.).
- **FR-008**: Lo storico DEVE registrare il tentativo con l'etichetta "Finale"; il pannello "Pronto all'esame?" DEVE contare l'Esame finale fra le simulazioni come l'esame completo [assunzione A3].
- **FR-009**: Le risposte dell'Esame finale DEVONO aggiornare statistiche, stato per domanda e lista di ripasso con le stesse regole dell'esame completo.
- **FR-010**: Con la data d'esame fra 0 e 7 giorni (ultimi 2 compresi), il piano del giorno DEVE proporre l'Esame finale al posto dell'esame completo e il suo pulsante DEVE essere in evidenza; altrimenti nessuna evidenza.
- **FR-015** (2026-12-16): Il piano del giorno DEVE proporre sempre una voce d'esame e NON DEVE proporre argomenti (lezioni, pratica su argomento o task, laboratori).
- **FR-016** (2026-12-16): Il pannello "Pronto all'esame?" DEVE mostrare la scheda **Domini** con i 4 domini: un dominio è spuntato quando sono viste almeno l'80% delle sue domande e le risposte giuste sono almeno il 75%; ogni riga mostra % di giuste e % di domande viste e, toccata, avvia la pratica sul dominio. Nessuna chiave nuova: si calcola da `saa_q`.
- **FR-011**: Un Esame finale in corso DEVE essere ripreso, abbandonato o consegnato con le stesse regole dell'esame in corso; è ammesso un solo esame o sprint in corso alla volta.
- **FR-012**: La fonte di ciascuna domanda DEVE restare legata al tentativo in corso anche dopo la ripresa (chiusura e riapertura dell'app), in modo che il risultato per fonte sia corretto.
- **FR-013**: L'interfaccia DEVE essere in italiano; domande e opzioni restano in inglese, come nel resto dell'app.
- **FR-014**: I progressi esportati e sincronizzati NON DEVONO cambiare formato: l'esame finale usa i dati già salvati (lista di ripasso, stato per domanda, statistiche) e non aggiunge chiavi da esportare.

### Key Entities

- **Esame finale (tentativo)**: un esame con tipo "finale"; per ogni domanda ricorda id, ordine delle opzioni, risposte date, segnalazione, tempo e **fonte**; durata 130 minuti.
- **Fonte**: una di ripasso, punti deboli, mai viste, altre; serve per la composizione e per il riepilogo del risultato.
- **Voce di storico**: come oggi (data, modalità, giuste, totale, punteggio), con modalità "Finale".

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Con almeno 26 domande in ripasso distribuite fra i domini, almeno il 35% delle 65 domande dell'Esame finale viene dalla lista di ripasso (contro lo 0% garantito dell'esame completo).
- **SC-002**: L'Esame finale rispetta sempre le quote 20/17/15/13 per dominio, in 100 composizioni di prova su progressi diversi, senza domande ripetute.
- **SC-003**: L'utente avvia l'Esame finale dalla home con un solo tocco e lo completa sul telefono a 360 px senza scroll orizzontale, nei temi chiaro e scuro.
- **SC-004**: Dopo la consegna l'utente vede in un'unica schermata quante domande di ripasso ha recuperato.
- **SC-005**: I file di progressi esportati prima e dopo la funzione restano reciprocamente importabili.

## Assumptions

- **A1**: Quote 40/30/resto per ripasso, punti deboli, mai viste: valore ragionevole per l'ultima settimana; si possono ritoccare in seguito senza cambiare la funzione.
- **A2**: Soglia "punti deboli" = la stessa già usata dall'app (almeno 10 risposte, meno del 70%), per argomenti e task statement.
- **A3**: L'Esame finale conta fra le simulazioni del pannello "Pronto all'esame?" come l'esame completo; poiché è più difficile per costruzione, il punteggio è prudente, che va bene a due settimane dall'esame.
- **A4**: L'Esame finale è sempre disponibile; la data d'esame serve solo per l'evidenza e il piano del giorno.
- **A5**: Nessun contenuto nuovo (domande, lezioni): la funzione usa la banca e i progressi esistenti, quindi nessun controllo di originalità o di fonti AWS è coinvolto.
- **A6**: Il periodo "settimana finale" è 7 giorni, coerente con il piano esistente che riserva gli ultimi giorni al ripasso.

## Dependencies

- Lista di ripasso e stato per domanda (spec 018), statistiche per argomento e task (spec 024, 026), data d'esame e piano del giorno (spec 020, 025), modalità esame esistente con timer, revisione e ripresa, tempo per domanda (spec 022).
