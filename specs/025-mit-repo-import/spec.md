# Feature Specification: Integrazione dei contenuti open (MIT) del repository SAA-C03 di ChathurangaVKD

**Feature Branch**: `feature/mit-repo-import`

**Created**: 2026-12-11

**Status**: Draft

**Input**: User description: "questo sito open https://github.com/ChathurangaVKD/AWS-Certified-Solutions-Architect-Associate-SAA-C03 ha tutta una serie di informazioni utilizzabili vorrei integrarle nel mio software dove ha valore aggiunto"

**Aggiunta (2026-12-11)**: "ti integro altri link per metodi di studio: `docs/study-guides/STUDY-ROADMAP.md` e https://chathurangavkd.github.io/AWS-Certified-Solutions-Architect-Associate-SAA-C03/#modules"

## Contesto e decisioni di scope

Il repository (480 stelle, aggiornato il 2026-12-07) contiene materiale di studio SAA-C03 sotto **licenza MIT** ("Copyright (c) 2025 AWS Solution Architect Study Guide Contributors"). La sua `CONTENT-POLICY.md` dichiara solo contenuti originali (niente dump, niente materiale a pagamento). Controllo fatto: nessuna sequenza di 10 parole in comune con i set Tutorials Dojo dell'utente in un campione di 9 file (domande, flashcard, diagrammi, pattern, revisioni).

Contenuto rilevato: **298 domande** di pratica in 13 aree (brevi: mediana 23 parole, 7 a risposta multipla; anche in forma strutturata nel simulatore del sito, `simulator/questions.js`; 0 sequenze di 10 parole in comune con i set TD), domande di rinforzo e "incorrect areas", **~150 flashcard**, **diagrammi Mermaid** per 13 aree, un **master sheet dei pattern architetturali**, note "fast/ultra-fast learn", log personali di practice test (`exam-reviews/`), uno **STUDY-ROADMAP** (percorsi per tempo disponibile, routine giornaliera, checklist pre-esame, criteri di prontezza 85%) e **14 playbook interattivi** con mini-simulatori (policy IAM, CIDR, SG vs NACL, allarmi M-of-N, DR, costi, trasferimento dati, Athena/Kinesis).

Decisioni prese con l'utente (2026-12-11):

| Tema | Decisione |
|---|---|
| Cosa integrare | **Domande riscritte** (solo su concetti che la banca non copre), **flashcard nuove**, **schemi** per gli argomenti dell'atlante senza schema, **pattern architetturali** come sezione di studio. |
| Attribuzione e verifica | **Avviso MIT + link alla fonte** in un file dei crediti e nell'app; **ogni fatto ricontrollato** sulla documentazione AWS con la regola dei 3 mesi; servizi ritirati o chiusi ai nuovi clienti esclusi come risposta; ogni elemento importato porta l'indicazione della fonte. |
| Metodo di studio | Nel pannello "Pronto all'esame?" (spec 020): **piano per giorni rimasti** (percorso ultra-fast / fast / completo scelto dai giorni che mancano), **routine giornaliera** tradotta in modalità dell'app, **checklist pre-esame** per data, **soglia di prontezza 85%**. Gli hands-on lab del roadmap non si integrano (l'utente non ha un account AWS): i laboratori interattivi li sostituiscono. |
| Laboratori interattivi | Rifatti nello stile dell'app, offline e da telefono: **policy IAM e percorso del pacchetto SG/NACL**, **CIDR e subnet**, **resilienza e DR** (strategia da RPO/RTO, allarme M-of-N), **costi e dati** (mix Savings Plans/Spot/On-Demand, rete o trasferimento fisico, costo Athena, shard Kinesis). |
| Organizzazione | **Spec separata (025)**, rilasciabile da sola; si appoggia alla spec 023 (mini-lezioni obbligatorie per le domande nuove). Se la spec 024 è già su main, le domande importate ricevono anche tipo e qualificatore. |
| Escluso | I log personali dei practice test (`exam-reviews/`, nessun valore di studio, fonti dei test non verificabili), il PDF della exam guide incluso nel repository (si usa quello ufficiale online), le note "fast learn" (ridondanti con lezioni e glossario della spec 023). |

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Domande nuove sui concetti scoperti (Priority: P1)

L'utente si esercita e incontra domande nuove su servizi e funzionalità che prima la banca non toccava (individuati confrontando le 298 domande del repository con la banca). Sono riscritte nello stile d'esame (scenario realistico, opzioni bilanciate, qualificatore), con mini-lezione Feynman, fonti AWS e l'indicazione "Adattata da: repository open SAA-C03 (MIT)".

**Why this priority**: è il valore principale: copertura più ampia senza duplicare ciò che la banca ha già.

**Independent Test**: il report di copertura elenca i concetti del repository assenti dalla banca; ogni concetto scelto ha almeno una domanda nuova con mini-lezione e fonti valide; nessuna domanda nuova duplica una domanda esistente.

**Acceptance Scenarios**:

1. **Given** un concetto presente nel repository e assente dalla banca, **When** viene scelto per il blocco, **Then** esiste una domanda nuova in stile d'esame che lo verifica, con fonte AWS e mini-lezione.
2. **Given** una domanda del repository su un concetto già coperto dalla banca, **When** si fa il confronto, **Then** non viene importata.
3. **Given** una domanda del repository con un fatto superato o un servizio ritirato come risposta, **When** viene esaminata, **Then** è scartata o corretta secondo la documentazione attuale, e il report lo annota.
4. **Given** una domanda importata, **When** l'utente la vede nella correzione, **Then** trova l'indicazione della fonte (repository MIT) accanto alle fonti AWS.

---

### User Story 2 - Flashcard nuove (Priority: P2)

Le flashcard del repository che non duplicano le 128 esistenti diventano carte nuove (fronte = requisito o domanda breve, retro = servizio con il dettaglio che decide), in inglese, con fonte AWS e indicazione della provenienza.

**Why this priority**: allarga il ripasso rapido con poco sforzo; meno importante delle domande.

**Independent Test**: il numero di flashcard cresce; nessun fronte duplicato o quasi duplicato; ogni carta nuova ha fonte valida.

**Acceptance Scenarios**:

1. **Given** una flashcard del repository, **When** il suo concetto è già in una carta esistente, **Then** non viene importata.
2. **Given** una carta importata, **When** l'utente la gira, **Then** vede risposta, fonte AWS e provenienza.

---

### User Story 3 - Schemi per gli argomenti senza schema (Priority: P2)

Nell'atlante 6 argomenti oggi non hanno uno schema (EBS e instance store, file system e migrazione, monitoraggio, automazione e IaC, container, costi). L'utente trova uno schema per ciascuno, ispirato ai diagrammi del repository ma disegnato nello stile dell'atlante (leggibile a 360 px, temi chiaro e scuro, offline), con etichette in inglese; un secondo schema per argomenti già coperti è facoltativo e fuori dal blocco 1.

**Why this priority**: lo schema è parte della lezione Feynman ("Come leggere lo schema"); colma un buco visibile dell'atlante.

**Independent Test**: tutti i 22 argomenti hanno almeno uno schema; ogni schema nuovo è leggibile a 360 px in entrambi i temi; le lezioni di quegli argomenti spiegano lo schema.

**Acceptance Scenarios**:

1. **Given** l'atlante, **When** l'utente apre "Containers", **Then** vede uno schema (es. ECS/EKS con Fargate e EC2) e la sezione "Come leggere lo schema" della lezione.
2. **Given** il telefono offline, **When** apre uno schema nuovo, **Then** si vede come gli altri.

---

### User Story 4 - Pattern d'esame (Priority: P3)

L'utente consulta una sezione "Pattern d'esame": per ogni requisito tipico (es. "decouple + absorb spikes", "static website global, private bucket", "hybrid file access with local cache") l'architettura di riferimento, i servizi coinvolti, la trappola tipica e i collegamenti a glossario, confronti e pratica. Si raggiunge dal glossario e dall'atlante.

**Why this priority**: utile per il ripasso finale, ma in parte già coperto da glossario (mapping requisito → servizio) e confronti.

**Independent Test**: la sezione elenca i pattern; ogni pattern ha requisito, architettura, servizi, trappola, almeno un collegamento e una fonte AWS.

**Acceptance Scenarios**:

1. **Given** la sezione pattern, **When** l'utente tocca un servizio di un pattern, **Then** si apre la sua scheda del glossario.
2. **Given** l'esportazione Markdown del glossario, **When** l'utente esporta, **Then** i pattern sono inclusi.

---

### User Story 5 - Metodo di studio adattato ai giorni rimasti (Priority: P1)

L'utente ha impostato la data dell'esame (fine dicembre 2026). Il pannello "Pronto all'esame?" sceglie il percorso in base ai giorni che mancano (molti giorni → completo; 1–3 settimane → fast; pochi giorni → ultra-fast) e ogni giorno propone il piano: quali argomenti e lezioni, quale pratica, ripasso errori e flashcard, seguendo una routine (mattina: lezione + pratica mirata sui deboli; pomeriggio: laboratorio o domande di configurazione; sera: flashcard, ripasso errori, glossario). Nelle ultime due settimane compare la checklist pre-esame del periodo giusto (2 settimane, 1 settimana, giorno prima, giorno dell'esame), con voci da spuntare. Gli obiettivi di prontezza includono l'85% costante nelle simulazioni.

**Why this priority**: l'esame è tra poche settimane: un piano giornaliero concreto, legato alle modalità dell'app, vale subito più di altri contenuti.

**Independent Test**: con date d'esame diverse (60, 14, 5, 1 e 0 giorni) il pannello mostra il percorso, il piano del giorno e la checklist corretti; spuntare una voce della checklist resta salvato e viaggia con esporta/importa e sincronizzazione.

**Acceptance Scenarios**:

1. **Given** l'esame tra 14 giorni, **When** l'utente apre la home, **Then** vede il percorso "fast", il piano di oggi con almeno un'azione per mattina, pomeriggio e sera (ognuna apre la modalità corrispondente) e la checklist "2 settimane prima".
2. **Given** il giorno prima dell'esame, **When** apre la home, **Then** il piano è "solo ripasso leggero, niente argomenti nuovi" e compare la checklist del giorno prima.
3. **Given** le ultime simulazioni sotto l'85%, **When** guarda gli obiettivi, **Then** l'obiettivo "85% costante nelle simulazioni" risulta non raggiunto con il valore attuale.
4. **Given** nessuna data impostata, **When** apre la home, **Then** il pannello chiede la data come oggi e non mostra piano né checklist.

---

### User Story 6 - Laboratori interattivi (Priority: P2)

L'utente impara "facendo" con piccoli simulatori: inserisce una richiesta e vede passo passo come IAM la valuta (deny esplicito, SCP, policy di identità/risorsa, boundary, deny implicito); manda un pacchetto attraverso security group e network ACL e vede dove passa o viene bloccato (stateful/stateless, porte effimere); calcola gli indirizzi utilizzabili di un CIDR (5 riservati da AWS) e le sovrapposizioni tra VPC; sceglie la strategia DR da RPO, RTO e budget; vede quando scatta un allarme M-of-N; confronta il costo di un mix Savings Plans/Spot/On-Demand, il tempo per trasferire N TB in rete o con trasferimento fisico, il costo di una query Athena in base ai dati letti, il numero di shard Kinesis per un certo traffico. Ogni laboratorio ha la sua regola d'esame e collegamenti a lezione, glossario e pratica.

**Why this priority**: allena proprio le domande di configurazione e calcolo che la banca copre meno (spec 024), senza bisogno di un account AWS.

**Independent Test**: ogni laboratorio, con input noti, dà il risultato atteso (casi di prova verificati sulla documentazione AWS); funziona offline a 360 px in entrambi i temi.

**Acceptance Scenarios**:

1. **Given** il laboratorio IAM con una SCP che non permette l'azione e una policy di identità che la permette, **When** l'utente valuta, **Then** il risultato è "Deny" con il passo che lo decide evidenziato.
2. **Given** il laboratorio SG/NACL con NACL senza porte effimere in uscita, **When** l'utente invia una richiesta HTTPS, **Then** la richiesta entra ma la risposta è bloccata, con la spiegazione.
3. **Given** il laboratorio CIDR con `10.0.0.0/24`, **When** calcola, **Then** mostra 256 indirizzi, 5 riservati, 251 utilizzabili.
4. **Given** un laboratorio, **When** l'utente tocca "Pratica su questo argomento", **Then** parte la pratica sull'argomento collegato.

---

### Edge Cases

- **Fatto del repository in contrasto con la documentazione AWS** (limiti, prezzi, nomi cambiati): vale la documentazione; l'elemento è corretto o scartato; il report lo elenca.
- **Servizi ritirati o chiusi ai nuovi clienti** presenti nel repository (es. QLDB, Pinpoint, Snowball Edge): mai come risposta corretta; al massimo distrattori plausibili o note.
- **Novità con meno di 3 mesi**: solo come nota nella spiegazione.
- **Domande del repository troppo semplici** (pura definizione): si usano solo come segnale di concetto da coprire; la domanda nuova ha uno scenario.
- **Il repository cambia** dopo l'importazione: l'integrazione si riferisce a una versione fissata (commit) indicata nei crediti; aggiornamenti futuri sono un'altra spec.
- **Duplicati interni** (stesso concetto in domanda e flashcard del repository): un concetto può dare una domanda e una carta, ma non due domande quasi uguali.
- **Laboratorio di trasferimento dati**: i dispositivi Snowball Edge sono chiusi ai nuovi clienti: il confronto usa la rete (DataSync / Direct Connect) e le alternative attuali (es. AWS Data Transfer Terminal), mai Snowball come scelta consigliata.
- **Prezzi nei laboratori di costo**: i valori sono indicativi e datati (Region e data indicate); il risultato insegna il confronto, non il prezzo esatto.
- **Checklist del giorno dell'esame per esame online**: voci adattate (check-in del proctor, stanza, documento) come già nei Tips & tricks.
- **Diagrammi Mermaid con dettagli inesatti o superati**: lo schema nuovo segue la documentazione, non il diagramma.

## Requirements *(mandatory)*

### Functional Requirements

**Licenza e attribuzione**

- **FR-001**: Il progetto MUST includere un file dei crediti con il testo della licenza MIT del repository, il link e il commit di riferimento dell'importazione.
- **FR-002**: L'app MUST mostrare i crediti in un punto raggiungibile (es. nota in fondo alla home o nella scheda Ripasso) con link al repository.
- **FR-003**: Ogni domanda, flashcard, schema o pattern derivato dal repository MUST indicare la provenienza (attributo di fonte), visibile all'utente nella correzione, sul retro della carta o sotto lo schema/pattern.

**Verifica e qualità**

- **FR-004**: Ogni fatto importato MUST essere verificato sulla documentazione AWS ufficiale e rispettare la regola dei 3 mesi e il divieto di servizi dismessi come risposta; ogni elemento importato MUST avere almeno un `refs` ufficiale valido.
- **FR-005**: Le domande importate MUST rispettare tutte le regole della banca (stile d'esame con scenario, opzioni bilanciate R1–R4, id nuovi mai riusati, mini-lezione obbligatoria), tipo e qualificatore (spec 024, già su main) e superare `originality.py`; i servizi nuovi citati nelle risposte ricevono una scheda del glossario (spec 023) quando manca.
- **FR-006**: Prima di importare MUST esserci un confronto di copertura: concetti del repository (servizi, funzionalità, pattern) presenti o assenti nella banca e nelle flashcard; si importano solo elementi con valore aggiunto (concetto assente o raro).
- **FR-007**: Le domande e le flashcard nuove MUST NOT duplicare elementi esistenti (stessa risposta sullo stesso concetto con scenario simile; fronte simile).

**Schemi**

- **FR-008**: Ognuno dei 6 argomenti senza schema MUST ricevere uno schema nello stile dell'atlante, leggibile a 360 px in tema chiaro e scuro, disponibile offline, senza librerie esterne.
- **FR-009**: La lezione Feynman di quegli argomenti MUST spiegare lo schema ("Come leggere lo schema").

**Pattern**

- **FR-010**: La sezione "Pattern d'esame" MUST elencare pattern con: requisito (inglese, come nelle domande), architettura di riferimento, servizi (collegati al glossario quando hanno una scheda), trappola tipica, collegamenti a confronti/pratica, almeno una fonte AWS, provenienza.
- **FR-011**: I pattern MUST essere raggiungibili da glossario e atlante, disponibili offline e inclusi nell'esportazione Markdown del glossario.

**Metodo di studio**

- **FR-013**: Il pannello "Pronto all'esame?" MUST scegliere il percorso dai giorni rimasti (completo > 28 giorni; fast 7–28; ultra-fast < 7; ripasso leggero il giorno prima) e mostrare il piano di oggi con azioni per mattina, pomeriggio e sera, ognuna collegata a una modalità dell'app (lezione, pratica mirata, laboratorio, ripasso errori, flashcard, glossario, esame/Sprint).
- **FR-014**: Il piano MUST privilegiare argomenti e tipi deboli (statistiche esistenti) e, quando esiste, il ripasso spaziato; nelle ultime 48 ore MUST NOT proporre argomenti nuovi.
- **FR-015**: La checklist pre-esame MUST comparire per il periodo corrispondente alla data (2 settimane, 1 settimana, giorno prima, giorno dell'esame), con voci da spuntare salvate nei progressi (esporta/importa e sincronizzazione aggiornati).
- **FR-016**: Gli obiettivi di prontezza MUST includere "85% costante nelle simulazioni" (media delle ultime 3 simulazioni complete o Sprint) accanto agli obiettivi esistenti.

**Laboratori**

- **FR-017**: L'app MUST offrire i laboratori: valutazione IAM, pacchetto SG/NACL, CIDR e sovrapposizioni, strategia DR, allarme M-of-N, mix di acquisto EC2, trasferimento dati, costo Athena, shard Kinesis; ognuno con input, risultato spiegato passo passo, regola d'esame, fonti AWS, collegamenti a lezione/glossario/pratica e provenienza (playbook MIT).
- **FR-018**: I risultati dei laboratori MUST essere corretti per un insieme di casi di prova verificati sulla documentazione AWS; MUST funzionare offline, a 360 px, in entrambi i temi, senza librerie esterne.
- **FR-019**: I laboratori MUST NOT essere raggiungibili durante un esame o uno Sprint in corso.

**Report**

- **FR-012**: Un report MUST riportare: numero di elementi esaminati per tipo, importati, scartati (con motivo: duplicato, fatto superato, servizio ritirato, valore basso), e i concetti coperti per la prima volta.

### Key Entities

- **Elemento importato**: domanda, flashcard, schema o pattern derivato dal repository; ha provenienza (repository + commit), fonti AWS, stato di verifica.
- **Pattern d'esame**: id stabile, requisito, architettura, servizi, trappola, collegamenti, fonti, provenienza.
- **Crediti**: licenza MIT completa, link, commit di riferimento, elenco di cosa è stato derivato.
- **Percorso di studio**: ultra-fast / fast / completo / ripasso leggero, scelto dai giorni rimasti; piano del giorno per fasce (mattina, pomeriggio, sera) con azioni collegate alle modalità.
- **Checklist pre-esame**: periodo, voci, stato spuntato (salvato nei progressi).
- **Laboratorio**: id stabile, argomento, input, regole di calcolo, casi di prova, regola d'esame, fonti, provenienza.
- **Report di importazione**: conteggi esaminati/importati/scartati per tipo e motivo, concetti nuovi.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Il 100% dei concetti del repository marcati come "assenti dalla banca" e scelti per il blocco ha almeno una domanda nuova; nessuna domanda nuova duplica una domanda esistente.
- **SC-002**: Il 100% degli elementi importati ha provenienza visibile, almeno una fonte AWS valida e supera la validazione dei dati senza avvisi.
- **SC-003**: 22 argomenti su 22 hanno almeno uno schema nell'atlante, leggibile a 360 px senza scroll orizzontale in entrambi i temi.
- **SC-004**: La sezione pattern contiene almeno 40 pattern, ognuno con almeno un collegamento al glossario o a un confronto.
- **SC-005**: Il report rende conto del 100% degli elementi esaminati (importati + scartati con motivo).
- **SC-007**: Con 5 date d'esame di prova (60, 14, 5, 1, 0 giorni) il pannello mostra percorso, piano e checklist attesi nel 100% dei casi.
- **SC-008**: 9 laboratori su 9 danno il risultato atteso su tutti i loro casi di prova verificati.
- **SC-006**: Nessuna regressione: tutti i test e i controlli esistenti passano; uso offline invariato.

## Assumptions

- La licenza MIT permette riuso, modifica e pubblicazione con l'avviso di copyright e di licenza: è soddisfatta da FR-001–FR-003.
- La dichiarazione di originalità del repository (`CONTENT-POLICY.md`) è accettata, con il controllo a campione contro i set TD già fatto; un controllo completo di somiglianza con i set TD si ripete sugli elementi importati quando i set sono disponibili in locale (strumento della spec 024, se già presente).
- Le 298 domande del repository sono più semplici dell'esame: servono soprattutto a scoprire concetti; le domande nuove sono riscritte, non copiate.
- La versione del repository usata è quella del commit corrente al momento dell'implementazione, registrata nei crediti.
- L'esame dell'utente è a fine dicembre 2026: metodo di studio e domande (P1) prima di laboratori, flashcard e schemi (P2), pattern per ultimi (P3).
- Gli hands-on lab del roadmap richiedono un account AWS, che l'utente non ha (spec 016): i laboratori interattivi ne sono il sostituto.
- La soglia dell'85% (roadmap) è più alta del 72% di superamento: è un margine di sicurezza, non la soglia d'esame.
