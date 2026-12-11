# Feature Specification: Tipi di domanda e domande sulle lacune

**Feature Branch**: `feature/question-types`

**Created**: 2026-12-11

**Status**: Draft

**Input**: User description: "[8 set di Tutorials Dojo in `exam prep 11/`] usa queste domande integrandole e usale come base per la review del tipo di domande insieme a quelle AWS"

## Contesto e decisioni di scope

I file indicati sono 8 set di pratica commerciali (Tutorials Dojo, 479 domande: 7 set da 65 e un set bonus da 24) che l'utente possiede. Sono **protetti da copyright** come la dispensa del corso, e il simulatore è **pubblico**: il loro testo non può entrare nel repository, né copiato né parafrasato.

Decisioni prese con l'utente (2026-12-11):

| Tema | Decisione |
|---|---|
| Uso dei set Tutorials Dojo | **Solo analisi**: argomenti, servizi, tipi di domanda, qualificatori, trappole ricorrenti. Nel repository restano solo **numeri aggregati** e **concetti** (es. "S3 Object Lambda come distrattore", "Select THREE su policy IAM"), mai testo, scenari o opzioni. |
| "Quelle AWS" | La **AWS Certified Solutions Architect Official Study Guide** fornita dall'utente (1ª edizione 2017, esame SAA-C00): solo per formati e tipi di domanda, mai per i fatti (superati); la exam guide SAA-C03 per formati e pesi. Le domande d'esempio pubbliche SAA-C03 si aggiungono se l'utente scarica il PDF. |
| Review dei tipi | Tre risultati: **tipi di domanda nell'app** (ogni domanda ha un tipo, statistiche e pratica per tipo), **report di confronto** tra banca, set TD ed esempi AWS, **calibrazione della banca** sui tipi sotto-rappresentati. |
| Volume | **Quante ne servono** per coprire le lacune emerse, a blocchi successivi; ogni domanda nuova è **originale**, verificata sulla documentazione AWS e con la sua mini-lezione (regola della spec 023). |

Profilo già misurato dei set TD (solo conteggi): 479 domande; 65 "Select TWO" (14%) e 2 "Select THREE"; domini Secure 141, Resilient 121, High-Performing 143, Cost-Optimized 49 (il set bonus non indica il dominio). La banca oggi: 626 domande, 57 "Choose two" (9%), nessuna "Choose three".

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Esercitarsi per tipo di domanda (Priority: P1)

L'utente sa che all'esame ci sono domande di **forma** diversa (scegli il servizio, leggi una policy, trova il guasto, scegli due o tre risposte…) e vuole allenarsi proprio su quelle che sbaglia di più. Nella Pratica mirata trova un filtro **Tipo di domanda**; ogni domanda mostra il suo tipo nel momento della correzione (non durante l'esame); in home una sezione mostra la percentuale di risposte giuste per tipo e segnala i tipi deboli.

**Why this priority**: è la parte che l'utente usa ogni giorno fino all'esame; trasforma la review dei tipi in allenamento mirato.

**Independent Test**: si avvia una pratica filtrata su un tipo e si verifica che tutte le domande proposte siano di quel tipo; dopo alcune risposte la statistica per tipo in home si aggiorna.

**Acceptance Scenarios**:

1. **Given** la Pratica mirata, **When** l'utente sceglie il tipo "Lettura di policy e configurazioni", **Then** tutte le domande della sessione sono di quel tipo, combinabile con i filtri di dominio e argomento già esistenti.
2. **Given** una domanda in pratica, **When** l'utente verifica la risposta, **Then** vede il tipo e il qualificatore della domanda (es. "Scelta del servizio · LEAST operational overhead").
3. **Given** un esame o uno Sprint in corso, **When** l'utente risponde, **Then** tipo e qualificatore non sono visibili (come dominio e argomento oggi); compaiono nella revisione dopo la consegna.
4. **Given** almeno 5 risposte per tipo, **When** l'utente apre la home, **Then** vede la percentuale di giuste per tipo e i tipi sotto il 70% sono evidenziati, con un pulsante "Pratica su questo tipo".

---

### User Story 2 - Domande originali sulle lacune (Priority: P1)

L'analisi dei set TD e degli esempi AWS mostra concetti, servizi e tipi di domanda che la banca non copre o copre poco. L'utente trova nella banca nuove domande **originali** su quelle lacune, nello stile d'esame, ciascuna con mini-lezione Feynman, fonti AWS e tipo assegnato.

**Why this priority**: è il motivo per cui l'utente ha fornito i set: arrivare all'esame senza argomenti scoperti.

**Independent Test**: il report delle lacune elenca i concetti mancanti; per ogni lacuna del blocco esiste almeno una domanda nuova che la copre, con mini-lezione e fonti valide; nessuna domanda nuova riprende testo, scenario o opzioni dei set TD.

**Acceptance Scenarios**:

1. **Given** il report delle lacune, **When** si guarda una lacuna chiusa da questo blocco, **Then** è indicata la domanda (o le domande) nuova che la copre.
2. **Given** una domanda nuova, **When** l'utente la incontra in pratica, **Then** ha mini-lezione, fonti ufficiali, tipo e qualificatore come le altre.
3. **Given** il controllo di originalità, **When** si confronta ogni domanda nuova con i set TD, **Then** nessuna supera la soglia di somiglianza stabilita (nessuna frase o opzione ripresa).

---

### User Story 3 - Domande "Choose three" e altri formati mancanti (Priority: P2)

Le domande a risposta multipla possono avere **tre** risposte giuste ("Select THREE"), come nei set di pratica e come ammesso dalla guida d'esame. L'app le gestisce in pratica, esame, revisione e mini-lezione, con il conteggio "Selezionate n/3".

**Why this priority**: un formato che l'utente potrebbe trovare all'esame e che oggi il simulatore non allena; pochi casi ma da non sbagliare per distrazione.

**Independent Test**: una domanda "Choose three" funziona in pratica (selezione di 3, verifica, mini-lezione con una riga per ogni opzione sbagliata) e in esame (conteggio, revisione, punteggio).

**Acceptance Scenarios**:

1. **Given** una domanda "Choose three", **When** l'utente seleziona le opzioni, **Then** vede "Selezionate n/3" e "Verifica" si abilita solo con 3 selezioni.
2. **Given** l'esame, **When** l'utente consegna con una "Choose three" corretta solo in parte, **Then** la domanda conta come sbagliata (come all'esame reale).

---

### User Story 4 - Report di confronto tra banca, set TD e Study Guide (Priority: P2)

L'utente (e il team) legge un report che confronta le tre fonti: distribuzione per dominio, argomento, servizio, tipo di domanda, qualificatore, lunghezza dello scenario, risposte multiple. Il report spiega dove la banca è diversa dall'esame e cosa è stato fatto per calibrarla.

**Why this priority**: è la "review del tipo di domande" richiesta; guida i blocchi di domande nuove e la calibrazione.

**Independent Test**: il report esiste, contiene le tabelle di confronto con i numeri delle tre fonti, l'elenco delle lacune con lo stato (chiusa / aperta) e nessun testo copiato dai set TD.

**Acceptance Scenarios**:

1. **Given** il report, **When** l'utente legge la sezione "Tipi di domanda", **Then** vede per ogni tipo la percentuale nella banca, nei set TD e negli esempi AWS, e l'obiettivo di calibrazione.
2. **Given** un tipo sotto-rappresentato nella banca, **When** si consulta il report dopo il blocco, **Then** la nuova percentuale è indicata accanto a quella iniziale.

---

### User Story 5 - Calibrare la banca esistente (Priority: P3)

Dove il confronto mostra differenze di stile (scenari troppo brevi per un tipo, qualificatori poco presenti, distrattori deboli), alcune domande esistenti vengono riviste senza cambiarne il significato, con le regole già in uso per la banca (id e risposte invariati, mini-lezione riletta se presente).

**Why this priority**: migliora la qualità complessiva ma vale meno delle domande nuove sulle lacune.

**Independent Test**: il confronto della banca con `main` mostra id, risposte, dominio e argomento invariati per le domande riviste; le mini-lezioni toccate sono rilette e marcate.

**Acceptance Scenarios**:

1. **Given** una domanda rivista, **When** si confronta con la versione precedente, **Then** id, risposta giusta, dominio e argomento non sono cambiati.

---

### Edge Cases

- **Domanda con più tipi possibili** (es. scelta del servizio *e* risposta multipla): il **formato** (singola, scegli 2, scegli 3) è una dimensione separata dal **tipo di ragionamento**; ogni domanda ha esattamente un tipo di ragionamento.
- **Domanda senza qualificatore** in maiuscolo: il qualificatore è "nessuno"; non si inventa.
- **Lacuna su un servizio dismesso o chiuso ai nuovi clienti** (es. un set TD che usa ancora un servizio ritirato): non diventa una domanda con quel servizio come risposta; al massimo un distrattore o una nota.
- **Lacuna su una novità recente** (meno di 3 mesi): la risposta usa il valore in vigore; la novità va solo nella spiegazione.
- **Fatti dei set TD in contrasto con la documentazione AWS attuale**: vale la documentazione; il report lo annota come "differenza".
- **Statistiche per tipo con pochi dati**: sotto 5 risposte per tipo non si mostra la percentuale.
- **Domanda nuova troppo simile a una esistente** della banca: non si aggiunge (controllo duplicati già presente).
- **Dati di progresso esistenti** (errori, statistiche, ripasso): restano validi; il tipo si ricava dalla domanda, non si salva nei progressi.

## Requirements *(mandatory)*

### Functional Requirements

**Tutela del copyright**

- **FR-001**: Il repository e l'app MUST NOT contenere testo, scenari, opzioni o spiegazioni dei set Tutorials Dojo, né parafrasi riconoscibili; dei set si conservano solo conteggi aggregati e nomi di concetti/servizi.
- **FR-002**: Ogni domanda nuova MUST superare un controllo automatico di originalità rispetto ai set TD presenti in locale (nessuna sequenza lunga di parole in comune con domande o opzioni), eseguibile solo sulla macchina dell'utente e mai pubblicato con il testo dei set.

**Tipi di domanda**

- **FR-003**: Ogni domanda della banca MUST avere un **tipo di ragionamento** da un elenco chiuso: scelta del servizio; architettura con qualificatore (costo, overhead, sicurezza, disponibilità, prestazioni); lettura di policy e configurazioni (JSON, route, CIDR, regole); troubleshooting (perché non funziona / cosa correggere); migrazione e ibrido; concetto e principio (Well-Architected, definizioni, comportamento di un servizio).
- **FR-004**: Ogni domanda MUST avere un **qualificatore** da un elenco chiuso (MOST cost-effective, LEAST operational overhead, MOST secure, highly available/resilient, best performance/lowest latency, fastest/least effort, nessuno), coerente con il testo della domanda.
- **FR-005**: Il **formato** (risposta singola, scegli 2, scegli 3) MUST derivare dal numero di risposte giuste e da "(Choose two.)" / "(Choose three.)" nel testo.
- **FR-006**: La Pratica mirata MUST offrire un filtro per tipo di ragionamento, combinabile con dominio e argomento.
- **FR-007**: Tipo e qualificatore MUST essere mostrati dopo la verifica in pratica e in Ripassa errori e nella revisione dopo la consegna; MUST NOT essere mostrati durante un esame o uno Sprint in corso.
- **FR-008**: La home MUST mostrare la percentuale di risposte giuste per tipo (da 5 risposte in su), evidenziare i tipi sotto il 70% e offrire "Pratica su questo tipo".
- **FR-009**: Le statistiche per tipo MUST essere calcolate dai progressi esistenti senza nuove chiavi salvate e senza cambiare il formato di esporta/importa e sincronizzazione.

**Risposte multiple a tre**

- **FR-010**: La banca MUST ammettere domande con tre risposte giuste su almeno sei opzioni, con "(Choose three.)" nel testo; app (pratica, esame, revisione, Sprint, ripasso, mini-lezione) MUST gestirle con le stesse regole delle "Choose two" (parzialmente giusta = sbagliata).

**Analisi, report e lacune**

- **FR-011**: Un report di confronto MUST riportare, per banca, set TD e Study Guide (più gli esempi SAA-C03 se disponibili): distribuzione per dominio, argomenti, servizi più citati, tipi, qualificatori, formati, lunghezza media degli scenari.
- **FR-012**: Il report MUST elencare le **lacune** (concetti, servizi, tipi o trappole presenti nei set TD o nella Study Guide e assenti o rari nella banca), con priorità, stato (aperta/chiusa) e domande nuove che le chiudono.
- **FR-013**: Le domande nuove MUST rispettare tutte le regole della banca: stile d'esame, fonti ufficiali verificate, regola dei 3 mesi, servizi dismessi mai come risposta, regole di lunghezza delle opzioni, id nuovi mai riusati, mini-lezione obbligatoria (spec 023), tipo e qualificatore.
- **FR-014**: I pesi d'esame per dominio (30/26/24/20%) MUST restare rispettati nella banca dopo l'aggiunta delle domande nuove, entro ±2 punti.
- **FR-015**: Le revisioni di domande esistenti (calibrazione) MUST lasciare invariati id, risposte, dominio e argomento, e MUST rileggere e rimarcare la mini-lezione se presente.

### Key Entities

- **Tipo di ragionamento**: categoria chiusa che descrive come si arriva alla risposta (6 valori, FR-003); uno per domanda.
- **Qualificatore**: il criterio che decide tra opzioni tutte "funzionanti" (7 valori, FR-004); uno per domanda.
- **Formato**: singola / scegli 2 / scegli 3, derivato dalle risposte.
- **Lacuna**: concetto, servizio, tipo o trappola mancante o raro nella banca; fonte (TD, esempi AWS), priorità, stato, domande che la coprono.
- **Report di confronto**: documento con le distribuzioni delle tre fonti, le lacune e gli obiettivi di calibrazione; solo numeri e nomi di concetti.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Il 100% delle domande della banca ha tipo e qualificatore; l'utente può avviare una pratica su un tipo con due tocchi dalla home.
- **SC-002**: Il report elenca tutte le lacune trovate; alla fine del blocco il 100% delle lacune ad alta priorità è chiuso da almeno una domanda nuova.
- **SC-003**: Il 100% delle domande nuove supera il controllo di originalità, la validazione della banca (zero avvisi), il controllo delle fonti e ha la mini-lezione.
- **SC-004**: La quota di risposte multiple nella banca si avvicina a quella dei set di pratica (dal 9% ad almeno il 12%) e la banca contiene almeno 5 domande "Choose three".
- **SC-005**: Nessun tipo di ragionamento presente nei set di pratica ha nella banca una quota inferiore alla metà di quella osservata.
- **SC-006**: Pesi per dominio della banca entro ±2 punti da 30/26/24/20% dopo il blocco.
- **SC-007**: Nessuna regressione: tutti i test e i controlli esistenti passano; nessuno scroll orizzontale a 360 px.

## Assumptions

- I set TD restano solo sul computer dell'utente (cartella `exam prep 11/`, non versionata); l'analisi e il controllo di originalità si eseguono lì.
- Gli esempi AWS sono le domande d'esempio pubbliche della guida d'esame SAA-C03; se il link cambia, si usa la versione più recente della guida.
- La classificazione per tipo e qualificatore delle 626 domande esistenti si fa una volta (con revisione), poi ogni domanda nuova nasce classificata.
- Il blocco 1 copre le lacune ad alta priorità; le altre restano nel report come blocchi successivi ("quante ne servono").
- Le domande nuove usano il prossimo id libero (da `q-0627`) e quindi richiedono la mini-lezione già prevista dalla spec 023.
- L'esame dell'utente è a fine dicembre 2026: la funzione di pratica per tipo e le lacune più importanti hanno la precedenza sulla calibrazione delle domande esistenti.
