# Feature Specification: Spiegazione di studio completa e pulizia dei servizi fuori scope

**Feature Branch**: `feature/study-explanations`

**Created**: 2026-12-12

**Status**: Draft

**Input**: User description: "verifica tutto il simulatore rispondendo alle domande e togli i servizi fuori scope; il fine ultimo è riuscire a capire le domande, ovvero individuare a che tipo di dominio appartiene (sicurezza, affidabilità…), capire in quel modo quale pattern della domanda d'esame va seguito e avere una spiegazione di studio come questa [esempio 'Question 14 - Network Load Balancer con Elastic IP'], senza le flashcard."

**Scelte dell'utente (12/12/2026)**:
- Fuori scope: **riscrivere** le domande con risposta fuori scope come domande nuove (id nuovi, vecchie cancellate) e togliere i distrattori fuori scope.
- Traduzione: **sì, solo nella spiegazione** (il quiz resta in inglese).
- Spiegazione: **tutta scritta a mano**, una per domanda, sul modello dell'esempio.

## Contesto

L'esempio fornito dall'utente è il modello della spiegazione di studio. Ha queste sezioni: intestazione (certificazione, dominio, topic, servizio principale, risposta corretta, difficoltà); confronto con la risposta scelta; 1 traduzione tecnica in italiano; 2 identificazione della risposta corretta (tabella requisito → come lo soddisfa, schema, esempio pratico); 3 analisi guidata (parole chiave, attributi, verbi e requisiti, concetti impliciti, sequenza logica, qualificatori e vincoli nascosti con tabella opzioni × requisiti, analisi dei distrattori, approfondimento sulla risposta scelta, tabella comparativa); 4 flashcard (**escluse**); 5 rule of thumb con albero decisionale; 6 trappole d'esame collegate; 7 riferimenti ufficiali AWS; sintesi da memorizzare.

La pagina inglese dei servizi fuori scope della guida SAA-C03 (letta il 12/12/2026) elenca, fra gli altri, AWS CDK, Cloud Map, Fault Injection Service, Personalize, Lightsail, CodeArtifact, CodeDeploy, CodeBuild, CodeCommit, AWS Tools and SDKs, tutti i servizi IoT e i servizi Elemental. Nella banca di 764 domande:
- **Risposta giusta fuori scope:** q-0155 (CloudFormation "o AWS CDK"), q-0212 (CDK), q-0363 (Cloud Map), q-0378 (FIS), q-0518 (Personalize), q-0519 (Kendra, assente da entrambi gli elenchi).
- **Solo distrattore fuori scope:** q-0213 (Lightsail), q-0272 (CDK), q-0906 (CodeArtifact), q-0907 (CodeDeploy), q-0519 (Personalize), q-0485 e q-0518 (Kendra).

L'esame dell'utente è a **fine dicembre 2026**. Le 764 spiegazioni complete sono un lavoro lungo, che si fa a blocchi in più sessioni. Le parti che servono subito all'esame hanno la priorità: pulizia del fuori scope, verifica delle risposte, riconoscimento di dominio e pattern.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Banca verificata e solo servizi in scope (Priority: P1)

Chi studia risponde solo a domande con la risposta giusta corretta e verificata, e non incontra mai un servizio fuori scope, né come risposta né come distrattore.

**Why this priority**: una risposta sbagliata nella banca insegna un errore all'esame, e studiare un servizio fuori scope è tempo perso a due settimane dall'esame.

**Independent Test**:
- La validazione dà errore se una risposta giusta nomina un servizio dell'elenco fuori scope.
- La validazione dà un avviso se lo nomina un distrattore.
- Le 6 domande indicate non esistono più e le loro sostitute sono nella banca.
- Il registro della verifica elenca ogni domanda con l'esito.

**Acceptance Scenarios**:

1. **Given** la banca dopo questa spec, **When** si esegue la validazione, **Then** nessuna risposta giusta e nessun distrattore nomina un servizio dell'elenco fuori scope della guida inglese, e la validazione stampa OK senza WARN.
2. **Given** chi ha nei progressi (errori, viste, ripasso) una delle domande cancellate, **When** apre l'app aggiornata, **Then** l'app funziona senza errori, quella domanda non compare più in nessuna modalità e i conteggi non la includono.
3. **Given** una domanda sostitutiva, **When** la si apre, **Then**:
   - è originale: supera il controllo di originalità;
   - riguarda lo stesso dominio e task con un servizio in scope;
   - ha tipo, qualificatore, mini-lezione e fonti AWS verificate;
   - ha un id nuovo mai usato.
4. **Given** la verifica di tutta la banca, **When** si apre il registro della verifica, **Then** per ogni domanda c'è l'esito: confermata, corretta (con la modifica) o sostituita. Ogni correzione di un fatto cita la pagina AWS che la giustifica.

---

### User Story 2 - Capire la domanda: dominio, pilastro e pattern (Priority: P1)

Chi studia, dopo aver risposto, vede subito tre cose:
- **dominio e task** della guida (es. "3 - Design High-Performing Architectures, 3.1");
- il **pilastro** che la domanda mette alla prova (sicurezza, resilienza, prestazioni o costi);
- il **pattern d'esame** da seguire (requisito → architettura), con il collegamento alla scheda del pattern.

Lo vede anche per le domande che non hanno ancora la spiegazione completa.

**Why this priority**: è l'obiettivo finale dichiarato dall'utente (riconoscere il tipo di domanda per applicare il pattern giusto). Si può avere per tutte le domande molto prima delle 764 spiegazioni complete.

**Independent Test**: si risponde a una domanda qualsiasi in pratica e si leggono dominio, task, pilastro e pattern. Nessuna domanda della banca è senza pilastro, e la validazione segnala le domande senza pattern.

**Acceptance Scenarios**:

1. **Given** una domanda qualsiasi, **When** si risponde, **Then** in cima alla spiegazione compaiono dominio con titolo ufficiale, task, pilastro e pattern d'esame (se la domanda ne ha uno), con target di tocco di almeno 44 px.
2. **Given** il pattern mostrato, **When** lo si tocca, **Then** si apre la scheda del pattern con requisito, architettura e trappola.
3. **Given** la banca, **When** si esegue la validazione, **Then**:
   - ogni domanda ha un pilastro tra i quattro ammessi;
   - un pattern indicato deve esistere.

---

### User Story 3 - Spiegazione di studio completa per ogni domanda (Priority: P2)

Chi studia, dopo aver risposto, apre la **spiegazione di studio** della domanda, strutturata come l'esempio dell'utente senza flashcard:
- intestazione;
- "Hai scelto X, la risposta giusta è Y", con il rimando alla sezione che spiega quell'errore;
- traduzione tecnica in italiano di domanda e opzioni;
- identificazione della risposta corretta: tabella requisiti, schema, esempio pratico;
- analisi guidata in 9 parti;
- rule of thumb con albero decisionale;
- trappole d'esame;
- riferimenti ufficiali;
- sintesi da memorizzare.

**Why this priority**: è lo strumento di studio profondo richiesto. Vale anche se arriva a blocchi: ogni blocco completato è utile subito.

**Independent Test**: si risponde sbagliando a una domanda con spiegazione completa. La spiegazione si apre con tutte le sezioni, cita l'opzione scelta e mostra l'approfondimento su quella opzione. A 360 px di larghezza la pagina non scorre in orizzontale: tabelle e schemi scorrono dentro il proprio riquadro.

**Acceptance Scenarios**:

1. **Given** una domanda con spiegazione completa, a cui si è risposto con l'opzione A sbagliata, **When** si apre la spiegazione, **Then**:
   - la prima riga dice "Hai scelto A (…), la risposta giusta è C";
   - l'approfondimento "perché non la tua risposta" riguarda A.
2. **Given** la stessa domanda con risposta giusta, **When** si apre la spiegazione, **Then** la prima riga conferma la risposta e l'approfondimento non viene mostrato come errore.
3. **Given** una domanda a risposta multiple, **When** si apre la spiegazione, **Then** il confronto elenca tutte le opzioni scelte e quelle giuste.
4. **Given** una domanda senza spiegazione completa, **When** si risponde, **Then** compare la mini-lezione attuale, senza errori.
5. **Given** il telefono offline dopo una prima visita, **When** si apre la spiegazione di una domanda già vista con la rete, **Then** la spiegazione si apre.
6. **Given** temi chiaro e scuro a 360 px, **When** si apre una spiegazione, **Then**:
   - testo, tabelle e schemi sono leggibili;
   - la pagina non scorre in orizzontale;
   - i pulsanti hanno target di almeno 44 px.

---

### User Story 4 - Avanzamento e manutenzione delle spiegazioni (Priority: P3)

Chi mantiene la banca:
- vede quante spiegazioni complete esistono, in totale e per argomento;
- scrive le spiegazioni a blocchi per argomento;
- viene avvisato quando una domanda cambia e la sua spiegazione va riletta.

**Why this priority**: senza misura e controllo, un lavoro su 764 domande in più sessioni perde pezzi o resta disallineato.

**Independent Test**:
- La validazione stampa il conteggio delle spiegazioni.
- Una spiegazione con una sezione obbligatoria mancante dà errore.
- Cambiando il testo di una domanda, lo strumento di controllo la segnala da rileggere.

**Acceptance Scenarios**:

1. **Given** una spiegazione senza la sezione dei distrattori, **When** si esegue la validazione, **Then** compare un errore con l'id della domanda.
2. **Given** una spiegazione che contiene una sezione flashcard, **When** si esegue la validazione, **Then** compare un errore.
3. **Given** una domanda modificata dopo la scrittura della sua spiegazione, **When** si esegue il controllo delle impronte, **Then** la domanda compare tra quelle da rileggere; dopo la rilettura si marca come riletta.
4. **Given** la banca, **When** si esegue la validazione, **Then** compare una riga del tipo "spiegazioni: N/764", con il dettaglio per argomento.

### Edge Cases

- Domanda cancellata presente nei progressi importati da file o dal gist: viene ignorata senza errori, come le chiavi delle vecchie flashcard.
- Domanda cancellata usata in un esame salvato e ripreso dopo la ricarica: l'esame riprende senza quella domanda e il punteggio resta coerente.
- Spiegazione che non si carica (rete assente e mai vista prima): compare la mini-lezione e un messaggio breve in italiano.
- Domanda a risposta multipla con risposta parzialmente giusta: il confronto indica quali opzioni scelte sono giuste e quali no.
- Domanda senza pattern d'esame adatto: si mostrano dominio, task e pilastro senza il pattern; la validazione lo segnala come avviso solo sopra una soglia.
- Pilastro ambiguo (es. una domanda di costi che richiede anche alta disponibilità): si indica il pilastro **dominante**, quello del qualificatore o del requisito decisivo. L'altro si cita nella sequenza logica.
- Fatti cambiati negli ultimi 3 mesi (regola dei 3 mesi): la spiegazione usa il valore d'esame e cita la novità solo come nota.
- Domanda sulle regole d'esame o sui concetti (Well-Architected, Region e AZ) senza un "servizio principale": l'intestazione indica il concetto principale.

## Requirements *(mandatory)*

### Functional Requirements

**Verifica e fuori scope (US1)**

- **FR-001**: L'elenco ufficiale dei servizi fuori scope, dalla pagina **inglese** della guida con la data di lettura, è salvato con la guida d'esame e usato dalla validazione.
- **FR-002**: La validazione dà **errore** se una risposta giusta nomina un servizio fuori scope e un **avviso** se lo nomina un distrattore. Kendra, assente da entrambi gli elenchi ufficiali, è trattato come fuori scope.
- **FR-003**: Le domande q-0155, q-0212, q-0363, q-0378, q-0518 e q-0519 vengono cancellate e sostituite da domande originali sullo stesso dominio e task, con risposta su servizi in scope. Le sostitute hanno id nuovi dal prossimo id libero. Gli id cancellati non si riusano.
- **FR-004**: Nelle domande q-0213, q-0272, q-0485, q-0906 e q-0907 i distrattori fuori scope sono sostituiti da distrattori in scope altrettanto plausibili. Risposta giusta, dominio e argomento non cambiano.
- **FR-005**: Tutte le domande della banca vengono verificate rispondendo a ognuna. L'esito si confronta con la risposta registrata e con la documentazione AWS ufficiale. Il risultato va in un registro della verifica: id, esito, motivo e fonte delle correzioni.
- **FR-006**: I progressi dell'utente che contengono id cancellati restano validi: l'app li ignora in tutte le modalità, nei conteggi, negli import e nella ripresa dell'esame.

**Dominio, pilastro e pattern (US2)**

- **FR-007**: Ogni domanda ha un **pilastro** tra sicurezza, resilienza, prestazioni e costi, coerente con il dominio. Il pilastro di default è quello del dominio; si cambia quando il requisito decisivo indica un altro pilastro.
- **FR-008**: Una domanda può avere un **pattern d'esame** tra quelli esistenti. La validazione controlla che il pattern esista e riporta quante domande ne sono prive.
- **FR-009**: Dopo la risposta, l'app mostra in cima alla spiegazione dominio (numero e titolo ufficiale), task, pilastro e pattern. Il pattern apre la sua scheda.

**Spiegazione di studio (US3)**

- **FR-010**: Ogni spiegazione di studio contiene, nell'ordine:
  - un'intestazione: certificazione, dominio, task, topic, servizio o concetto principale, risposta corretta, difficoltà su tre livelli;
  - la traduzione tecnica in italiano di domanda e opzioni;
  - l'identificazione della risposta corretta, con tabella requisito → come lo soddisfa, uno schema testuale e un esempio pratico illustrativo;
  - l'analisi guidata: parole chiave (originale, traduzione, indicazione tecnica), attributi e aggettivi, verbi e requisiti, concetti impliciti, sequenza logica del ragionamento, qualificatori e vincoli nascosti con tabella opzioni × requisiti, analisi di ogni distrattore, approfondimento per ogni opzione sbagliata, tabella comparativa per l'esame;
  - una o più rule of thumb con albero decisionale;
  - le trappole d'esame collegate;
  - i riferimenti ufficiali AWS;
  - la sintesi da memorizzare.
- **FR-011**: La spiegazione **non** contiene flashcard.
- **FR-012**: La prima riga confronta la risposta data con quella giusta, nominando le opzioni. Se la risposta è sbagliata, rimanda all'approfondimento sull'opzione scelta e lo mette in evidenza.
- **FR-013**: Lingua:
  - le spiegazioni sono in italiano;
  - nomi dei servizi, keyword originali, qualificatori, rule of thumb e sintesi usano i termini ufficiali AWS in inglese dove servono a riconoscere le parole d'esame;
  - domanda e opzioni restano in inglese nel quiz; la traduzione compare solo nella spiegazione.
- **FR-014**: Contenuti e fonti:
  - ogni fatto nella spiegazione (limiti, valori, comportamenti) è verificato sulla documentazione AWS ufficiale;
  - i riferimenti puntano solo a docs.aws.amazon.com o aws.amazon.com e superano il controllo dei link;
  - vale la regola dei 3 mesi;
  - nessun servizio ritirato o fuori scope compare come soluzione raccomandata.
- **FR-015**: Le spiegazioni si caricano **a richiesta**: l'avvio dell'app non scarica le 764 spiegazioni. Una spiegazione aperta almeno una volta resta disponibile offline.
- **FR-016**: Senza spiegazione completa, l'app mostra la mini-lezione attuale come oggi.
- **FR-017**: Layout mobile:
  - a 360 px tabelle, schemi e alberi scorrono dentro il proprio riquadro, senza scroll orizzontale della pagina;
  - i controlli hanno target di almeno 44 px;
  - testo e tabelle sono leggibili nei temi chiaro e scuro, con il fallback dei colori per i browser vecchi.

**Manutenzione (US4)**

- **FR-018**: La validazione controlla la struttura di ogni spiegazione:
  - sezioni obbligatorie presenti;
  - analisi presente per ogni opzione sbagliata;
  - riferimenti validi;
  - nessuna sezione flashcard.
  Stampa poi l'avanzamento totale e per argomento.
- **FR-019**: Ogni spiegazione porta l'impronta della domanda al momento della scrittura. Uno strumento elenca le spiegazioni da rileggere quando la domanda cambia e le marca come rilette su richiesta, come per le mini-lezioni.
- **FR-020**: Le domande nuove, dalle sostitute di questa spec in poi, devono avere la spiegazione completa. Per le domande esistenti la spiegazione si aggiunge a blocchi per argomento.

### Key Entities

- **Elenco fuori scope**: servizi e funzioni fuori scope della guida inglese, con categoria e data di lettura; si estende con eccezioni motivate (Kendra).
- **Domanda** (esistente), con due attributi nuovi:
  - pilastro: uno di quattro;
  - pattern d'esame: riferimento opzionale a un pattern esistente.
- **Spiegazione di studio**: una per domanda. Contiene intestazione, traduzione, identificazione, analisi guidata (con un approfondimento per ogni opzione sbagliata), rule of thumb, trappole, riferimenti, sintesi, impronta della domanda e data.
- **Registro della verifica**: una riga per domanda, con id, esito (confermata, corretta, sostituita), descrizione della modifica e fonte.
- **Pattern d'esame** (esistente): requisito → architettura, trappola, servizi, confronti; collegato dalle domande.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 0 risposte giuste e 0 distrattori con servizi fuori scope nella banca; validazione OK senza avvisi.
- **SC-002**: Il registro della verifica ha un esito per il 100% delle domande.
- **SC-003**: Il 100% delle domande mostra dominio, task e pilastro dopo la risposta. Almeno l'80% mostra anche un pattern d'esame.
- **SC-004**: Le spiegazioni di studio complete coprono il 100% delle domande alla fine della spec. L'avanzamento è misurabile in ogni momento come N/totale.
- **SC-005**: L'apertura dell'app sul telefono non scarica le spiegazioni: il peso del primo avvio non cresce di più del 5% rispetto a oggi.
- **SC-006**: Una spiegazione si apre in meno di 1 secondo dopo il tocco su una rete mobile normale, e subito se già vista.
- **SC-007**: A 360 px, in tutti i test automatici su temi chiaro e scuro: 0 casi di scroll orizzontale della pagina e 0 controlli sotto i 44 px.
- **SC-008**: Chi studia, data una domanda nuova, ne indica dominio e pilastro corretti; lo misura la pratica per dominio nelle sessioni successive (obiettivo personale dell'utente, non un test automatico).

## Assumptions

- L'elenco fuori scope ufficiale "non è esaustivo". Si usa così com'è, più Kendra, che non compare in nessuno dei due elenchi e non riguarda i ruoli dell'esame. Altri servizi non elencati (es. Security Lake, Audit Manager, Billing Conductor) restano ammessi, perché collegati ai task della guida.
- Il "servizio" AWS Tools and SDKs fuori scope riguarda gli SDK come prodotto. Il concetto di credential chain dell'SDK in q-0591 resta, perché la domanda valuta i ruoli IAM.
- Il pilastro segue i quattro domini della guida: sicurezza = dominio 1, resilienza = 2, prestazioni = 3, costi = 4. Operational Excellence e Sustainability compaiono nelle domande Well-Architected, ma come pilastro si usa quello del dominio.
- La difficoltà ha tre livelli (base, intermedia, avanzata) ed è assegnata a giudizio durante la scrittura.
- La traduzione in italiano è tecnica e fedele. I nomi dei servizi e dei termini AWS non si traducono.
- Dopo la risposta resta in vista la mini-lezione, come lettura rapida. La spiegazione completa si apre con un tocco, in un foglio a tutta altezza (decisione del piano, research R8): 6.000 caratteri sotto ogni domanda rallenterebbero la pratica.
- Lo schema testuale è in caratteri (come nell'esempio) e non richiede immagini.
- La scrittura delle 764 spiegazioni avviene in più sessioni, a blocchi per argomento. L'ordine dà priorità agli argomenti più pesati dalla guida e a quelli con più errori dell'utente. Le US1 e US2 si pubblicano prima.
- Il materiale di terzi resta solo analisi; le domande sostitutive superano il controllo di originalità.
