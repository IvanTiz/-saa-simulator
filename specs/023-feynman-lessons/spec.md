# Feature Specification: Lezioni Feynman, glossario e collegamenti dopo ogni risposta

**Feature Branch**: `feature/feynman-lessons`

**Created**: 2026-12-11

**Status**: Draft

**Input**: User description: "`exam prep 11/exam prep 11/SAA-C03_Prompt-.md` utilizza questo file come specifica per riformulare il mio simulatore; nelle spiegazioni usiamo il metodo Feynman; fammi domande per chiarire lo scope; non più domande e basta ma imparare il metodo dopo ogni risposta e collegamenti; `AWS-EXAMPREP.txt` usa anche questo txt come info di esempio"

**Aggiunta (2026-12-11, /speckit-plan)**: "sessione FAQ con glossari che mi permetta di convogliare tutti i ragionamenti in un unico schema: tipo di servizio, caratteristiche, correlazione e tips di ragionamento per rispondere alle domande; SEMPRE disponibile ed esportabile; stile: Sintesi da memorizzare (X → Y) e Mapping Requisito → Servizio → Funzionalità, con note, caratteristiche, cosa ha e cosa non ha"

## Contesto e decisioni di scope

Il file di esempio (`SAA-C03_Prompt-.md`) mostra come una sola domanda (VPC Flow Logs) diventa una lezione: risposta corretta e perché, schema, keyword della domanda, verbi e requisito reale, qualificatori e vincoli nascosti, analisi di ogni distrattore, tabella dei servizi confondibili, regole d'esame (rule of thumb), riferimenti ufficiali, sintesi da memorizzare. Oggi il simulatore mostra dopo la risposta solo una spiegazione in prosa di 2–4 frasi: l'utente impara *la risposta* a quella domanda, non *il metodo* per arrivarci.

Decisioni prese con l'utente (2026-12-11):

| Tema | Decisione |
|---|---|
| Lingua | **Ibrida**: spiegazione e ragionamento in italiano; keyword, nomi dei servizi, qualificatori ("MOST cost-effective"), tabelle di confronto e regole d'esame in inglese, con i termini ufficiali AWS. Domanda e opzioni restano in inglese: **nessuna traduzione** della domanda. |
| Copertura | **22 lezioni complete per argomento** + per ogni domanda una **mini-lezione** strutturata (keyword, requisito, distrattori, regola, collegamenti). |
| Metodo Feynman | **Solo spiegazione in stile Feynman** (concetto detto in parole semplici, analogia quotidiana, perché, trappola). Nessuna interazione in più: l'utente non deve scrivere né autovalutarsi. |
| Collegamenti | Scheda argomento + schema dell'atlante; flashcard correlate; tabella "servizi confondibili". (Le "domande simili" sono escluse.) |
| `AWS-EXAMPREP.txt` | **Solo esempio di stile** (tono diretto, "trucco per l'esame", keyword → servizio). Il contenuto si riscrive dalla documentazione AWS; nessun fatto viene preso dagli appunti. |
| Ordine | **Prima le più utili**, poi a blocchi fino a coprire tutte le 626 domande. Una domanda senza mini-lezione mostra la spiegazione attuale. |
| Dove | Pratica mirata (dopo "Verifica"), revisione di Esame e Sprint (dopo la consegna), Ripassa errori, Atlante (lezione per argomento). Mai durante un esame o uno Sprint in corso. |
| Glossario e FAQ (aggiunta 2026-12-11) | Una sezione **Glossario** sempre disponibile (scheda fissa accanto a Simulatore e Ripasso, offline), nascosta solo durante Esame e Sprint non consegnati. Una **scheda unica per servizio** con lo stesso schema per tutti: tipo di servizio, sintesi "X → Y", caratteristiche (cosa ha), cosa **non** ha/non fa, funzionalità chiave, correlazioni, tips di ragionamento, mapping requisito → servizio → funzionalità, note. In più una **FAQ** di ragionamento e una vista **Sintesi da memorizzare**. Esportabile in **Markdown** e **stampa/PDF**. Copertura: i servizi della banca in scope per l'esame (~120) con le funzionalità chiave dentro la scheda del servizio, a blocchi, prima i più frequenti. |

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Mini-lezione dopo ogni risposta in pratica (Priority: P1)

Durante la Pratica mirata l'utente risponde a una domanda e tocca "Verifica". Sotto l'esito, al posto della sola spiegazione in prosa, vede una mini-lezione divisa in sezioni brevi e sempre nello stesso ordine:

1. **In parole semplici** (italiano): il concetto che decide la domanda spiegato come a chi non conosce AWS, con un'analogia quotidiana quando aiuta (es. "Flow Logs è il registro delle chiamate del centralino: chi ha chiamato chi, a che ora, quanto è durata; non registra cosa vi siete detti").
2. **Keyword**: 2–5 parole o locuzioni prese letteralmente dalla domanda (in inglese), ognuna con cosa indica (in italiano).
3. **Requisito reale**: cosa chiede davvero la domanda, con il qualificatore che decide tra opzioni tutte "funzionanti" (MOST cost-effective, LEAST operational overhead, MOST secure…) ed eventuali vincoli nascosti.
4. **Perché la risposta giusta**: il motivo, in una o due frasi.
5. **Perché le altre no**: una riga per **ogni** opzione sbagliata, che nomina la confusione su cui conta il distrattore (es. "confonde API auditing con network logging").
6. **Regola d'esame**: una rule of thumb riusabile su altre domande (in inglese, es. "Network traffic → VPC Flow Logs; API calls → CloudTrail").
7. **Collegamenti**: scheda dell'argomento con il suo schema, flashcard correlate, tabella dei servizi confondibili (se esiste per quel concetto), fonti ufficiali AWS.

**Why this priority**: è il cuore della richiesta ("imparare il metodo dopo ogni risposta"): la pratica è la modalità che l'utente usa di più e ogni domanda risposta diventa un'occasione per allenare il ragionamento, non solo per memorizzare la risposta.

**Independent Test**: si avvia una Pratica su un argomento con mini-lezioni, si risponde (sia giusto sia sbagliato) e si verifica che dopo "Verifica" compaiano tutte le sezioni nell'ordine previsto, che ogni opzione sbagliata abbia la sua riga, e che i collegamenti portino alla scheda dell'argomento, alle flashcard e al confronto.

**Acceptance Scenarios**:

1. **Given** una domanda con mini-lezione, **When** l'utente tocca "Verifica", **Then** vede l'esito e le sezioni 1–7 nell'ordine indicato, con le keyword in inglese e la spiegazione in italiano.
2. **Given** una domanda "Choose two" con mini-lezione, **When** l'utente verifica, **Then** "Perché la risposta giusta" copre entrambe le risposte corrette e "Perché le altre no" ha una riga per ognuna delle tre opzioni sbagliate.
3. **Given** una domanda senza mini-lezione (blocco non ancora scritto), **When** l'utente verifica, **Then** vede la spiegazione attuale e i collegamenti all'argomento come oggi, senza sezioni vuote né errori.
4. **Given** la mini-lezione aperta, **When** l'utente tocca il collegamento alla scheda dell'argomento o a un confronto, **Then** lo apre e può tornare alla stessa domanda senza perdere la risposta data né il punto della pratica.
5. **Given** il telefono a 360 px in tema chiaro o scuro, **When** la mini-lezione è aperta, **Then** il testo è leggibile, le tabelle non causano scroll orizzontale della pagina e ogni collegamento ha un'area di tocco di almeno 44 px.

---

### User Story 2 - Lezione Feynman per argomento nell'atlante (Priority: P1)

Nella scheda di ognuno dei 22 argomenti dell'atlante l'utente trova una sezione "Lezione" che spiega l'argomento con il metodo Feynman, sul modello del file di esempio:

- **L'idea in una frase** (italiano semplice) e un'**analogia** quotidiana;
- **Come funziona**: lo schema già presente nell'atlante, con una spiegazione breve dei blocchi;
- **Servizi confondibili**: le tabelle di confronto pertinenti (servizio → cosa osserva/fa → domanda a cui risponde);
- **Regole d'esame**: 3–8 rule of thumb in inglese, nello stile "keyword → servizio" (es. "Windows + SMB + Active Directory → FSx for Windows File Server");
- **Trappole tipiche**: gli errori di ragionamento più comuni su quell'argomento (detection ≠ investigation ≠ prevention, "fully managed" esclude ciò che richiede istanze da gestire…);
- **Sintesi da memorizzare**: poche righe in inglese;
- collegamenti a flashcard dell'argomento, pratica sull'argomento e fonti ufficiali.

**Why this priority**: senza il quadro d'insieme la mini-lezione resta isolata; la lezione per argomento è il "capitolo" a cui ogni mini-lezione rimanda ed è utile da subito, anche prima che tutte le 626 mini-lezioni siano scritte.

**Independent Test**: si apre ogni scheda dell'atlante e si verifica la presenza di tutte le parti della lezione, dei collegamenti funzionanti e dell'assenza di scroll orizzontale a 360 px.

**Acceptance Scenarios**:

1. **Given** l'atlante, **When** l'utente apre un argomento qualsiasi dei 22, **Then** trova la sezione "Lezione" con idea, analogia, regole d'esame, trappole, sintesi e almeno una fonte ufficiale.
2. **Given** una lezione di argomento con una tabella dei servizi confondibili, **When** l'utente la apre su un telefono, **Then** la tabella resta leggibile (scorre al suo interno o si impila) senza allargare la pagina.
3. **Given** una lezione di argomento, **When** l'utente tocca "Pratica su questo argomento" o "Flashcard", **Then** parte la modalità corrispondente filtrata su quell'argomento, come oggi.

---

### User Story 3 - Lezioni nella revisione di Esame, Sprint e Ripassa errori (Priority: P2)

Dopo la consegna di un Esame completo o di uno Sprint, nella revisione delle domande (sbagliate, segnate, più lente, tutte) ogni domanda mostra la stessa mini-lezione della pratica. Nel "Ripassa errori" la mini-lezione compare dopo ogni risposta. Durante un esame o uno Sprint in corso non compare nulla (nessun indizio prima della consegna).

**Why this priority**: è nella revisione degli errori che il metodo serve di più, ma la funzione è utile solo dopo che la User Story 1 esiste.

**Independent Test**: si consegna uno Sprint con almeno una risposta sbagliata e si controlla che la revisione mostri la mini-lezione; si verifica che prima della consegna nessuna sezione della lezione sia visibile.

**Acceptance Scenarios**:

1. **Given** un esame o uno Sprint in corso, **When** l'utente risponde, **Then** non vede né esito né lezione (comportamento attuale invariato).
2. **Given** la revisione dopo la consegna, **When** l'utente apre una domanda sbagliata con mini-lezione, **Then** vede la sua risposta, quella corretta e la mini-lezione completa.
3. **Given** il Ripassa errori, **When** l'utente verifica una risposta, **Then** vede la mini-lezione come in pratica, e "Non sono sicuro" e il ripasso spaziato funzionano come oggi.

---

### User Story 4 - Tabelle dei servizi confondibili (Priority: P2)

L'utente consulta una raccolta di tabelle di confronto tra servizi che l'esame mette spesso uno contro l'altro (es. VPC Flow Logs vs CloudTrail vs CloudWatch vs AWS Health vs GuardDuty vs AWS Config vs Traffic Mirroring; SQS vs SNS vs EventBridge vs Kinesis; EFS vs FSx vs EBS vs S3 vs Storage Gateway; strategie di DR; gateway vs interface endpoint; Security Group vs Network ACL). Ogni tabella ha righe "servizio → cosa fa/osserva → domanda a cui risponde → keyword tipiche", una regola d'esame finale e le fonti. Ogni confronto si raggiunge dalle mini-lezioni e dalle lezioni di argomento che lo citano.

**Why this priority**: i distrattori dell'esame sono quasi sempre servizi confondibili: una tabella condivisa evita di ripetere lo stesso confronto in decine di mini-lezioni e dà all'utente un punto unico di ripasso.

**Independent Test**: si apre un confronto da una mini-lezione e dall'atlante, si verifica che contenga tutti i servizi citati come distrattori nelle domande che lo collegano, e che ogni riga abbia le quattro colonne.

**Acceptance Scenarios**:

1. **Given** una mini-lezione i cui distrattori sono servizi confondibili, **When** l'utente tocca "Confronta", **Then** si apre la tabella che contiene sia il servizio corretto sia quelli dei distrattori.
2. **Given** la scheda Ripasso, **When** l'utente cerca i confronti, **Then** trova l'elenco completo delle tabelle e può aprirle una per una.

---

### User Story 5 - Glossario e FAQ: un unico schema per ragionare (Priority: P1)

L'utente vuole convogliare tutti i ragionamenti in **un unico schema** da consultare in qualsiasi momento di studio. Apre la scheda **Glossario** (sempre presente nella barra in alto, anche offline) e trova:

- **Schede servizio**, tutte con le stesse sezioni, nello stile degli appunti dell'utente:
  - **Tipo**: categoria (Compute, Storage, Database, Networking, Security, Monitoring, Integration, Analytics, Migration, Management, Cost), modello (serverless / managed / self-managed on EC2) e ambito (Global / Regional / AZ);
  - **In una riga**: la sintesi "Service → what it is for" (es. `VPC Flow Logs → Network Traffic`);
  - **Cosa ha**: caratteristiche che l'esame usa (limiti, protocolli, scalabilità, durabilità, prezzo);
  - **Cosa non ha / non fa**: i limiti che rendono sbagliato un distrattore (es. "Not a shared file system", "Does not capture packet payload");
  - **Funzionalità chiave**: le feature del servizio con la loro sintesi (es. in Amazon VPC: Flow Logs, gateway/interface endpoints, peering);
  - **Correlazioni**: servizi alternativi, complementari, spesso confusi, di cui fa parte;
  - **Trucchi per l'esame** (tips di ragionamento): keyword → scelta, qualificatori che lo favoriscono o lo escludono;
  - **Mapping requisito → servizio → funzionalità**: uno o più alberi come nell'esempio (`Identificare la destinazione del traffico └── Amazon VPC └── VPC Flow Logs └── Flow Log Records └── dstaddr`);
  - **Note** e **fonti** ufficiali.
- **Sintesi da memorizzare**: tutte le righe "X → Y" raggruppate per categoria, in un blocco monospazio da ripassare in pochi minuti.
- **FAQ di ragionamento**: domande ricorrenti dell'esame ("Rilevare, indagare o bloccare?", "Quando gateway endpoint e quando interface endpoint?", "Pilot light o warm standby?") con risposta breve e i servizi collegati.
- **Ricerca e filtri** per nome, categoria e argomento.
- **Esporta**: un file Markdown con tutte le schede (o quelle filtrate) nello stile dell'esempio, e una versione **stampabile/PDF**.

Dalle mini-lezioni, dalle lezioni di argomento e dai confronti, il nome di un servizio con scheda apre la scheda nel pannello sovrapposto.

**Why this priority**: è la richiesta esplicita dell'utente di avere un unico schema mentale per tutti i servizi, consultabile sempre e portabile fuori dall'app (stampa, note personali). Funziona anche prima che le mini-lezioni coprano tutta la banca.

**Independent Test**: si apre la scheda Glossario dalla home, dall'atlante e da una pratica dopo "Verifica"; si controlla che ogni scheda abbia tutte le sezioni, che la ricerca trovi "Flow Logs" dentro Amazon VPC, che l'esportazione produca un file Markdown con le schede e gli alberi, e che durante un esame la scheda non sia raggiungibile.

**Acceptance Scenarios**:

1. **Given** qualsiasi schermata tranne un Esame o uno Sprint in corso, **When** l'utente tocca "Glossario", **Then** si apre il glossario; tornando indietro ritrova la schermata e la domanda di prima con lo stato invariato.
2. **Given** un Esame o uno Sprint non consegnato, **When** l'utente cerca il Glossario, **Then** non è raggiungibile (né dalla barra né dai collegamenti) fino alla consegna.
3. **Given** il glossario, **When** l'utente apre "Amazon EFS", **Then** vede tipo, sintesi, cosa ha, cosa non ha, funzionalità, correlazioni (es. "confuso con: FSx for Windows File Server, Amazon EBS"), tips, almeno un mapping requisito → servizio → funzionalità e almeno una fonte.
4. **Given** il glossario, **When** l'utente scrive "flow logs" nella ricerca, **Then** trova la scheda Amazon VPC con la funzionalità VPC Flow Logs evidenziata.
5. **Given** il glossario, **When** l'utente tocca "Esporta Markdown", **Then** scarica un file `.md` con: Sintesi da memorizzare in blocchi `text`, una sezione per scheda con tutte le parti, i mapping come alberi `└──`, la FAQ e le fonti; **When** tocca "Stampa / PDF", **Then** la stampa mostra tutte le schede espanse, senza pulsanti né barre.
6. **Given** il telefono offline, **When** l'utente apre il glossario ed esporta, **Then** entrambe le cose funzionano.
7. **Given** una correlazione verso un altro servizio, **When** l'utente la tocca, **Then** si apre la scheda di quel servizio.

---

### Edge Cases

- **Domanda senza mini-lezione**: si mostra la spiegazione attuale; nessun riquadro vuoto, nessuna etichetta "in arrivo" a ogni domanda (al massimo un indicatore discreto di copertura nella home o nell'atlante).
- **Domanda modificata dopo la scrittura della mini-lezione** (testo, opzioni o risposta): la mini-lezione non deve più descrivere opzioni che non esistono; il controllo dei contenuti deve segnalarlo prima della pubblicazione.
- **Ordine delle opzioni mescolato**: le righe "Perché le altre no" devono riferirsi alle opzioni per contenuto, non per lettera (A/B/C/D cambiano a ogni esecuzione).
- **Collegamento a una flashcard, a un confronto o a un argomento inesistente**: il controllo dei contenuti lo blocca; nell'app un collegamento rotto non deve mai comparire.
- **Novità AWS recenti** (regola dei 3 mesi) e servizi dismessi: la mini-lezione segue le stesse regole della banca (es. Lambda resta 15 minuti; la novità va solo come nota).
- **Appunti dell'utente con fatti inesatti** (es. "CloudFront solo contenuti statici", "RDS 5 repliche"): non entrano nei contenuti; lo stile sì.
- **Uso offline**: lezioni e confronti devono funzionare offline come domande e flashcard.
- **Testo lungo sul telefono**- **Glossario incompleto** (blocchi non ancora scritti): si mostrano solo i servizi con scheda; un servizio senza scheda non è un collegamento; la copertura è indicata ("Schede: N").
- **Servizi dismessi o chiusi ai nuovi clienti**: possono avere una scheda solo se ancora utili come distrattori, marcati chiaramente "Not for new customers / retired" e mai suggeriti nei tips come risposta.
- **Esportazione durante un esame**: non disponibile (il glossario è nascosto).
- **Markdown esportato con caratteri speciali** (`|`, `*`, backtick nei testi): l'esportazione non deve rompere tabelle e blocchi.
: la mini-lezione non deve costringere a scorrere per trovare il pulsante "Avanti"; le sezioni meno essenziali (collegamenti, fonti) possono stare in fondo o essere comprimibili.

## Requirements *(mandatory)*

### Functional Requirements

**Contenuto — mini-lezione per domanda**

- **FR-001**: Ogni mini-lezione MUST contenere, in quest'ordine: spiegazione in parole semplici, keyword, requisito reale, perché la risposta giusta, perché le altre no, regola d'esame, collegamenti.
- **FR-002**: Le keyword MUST essere 2–5 e comparire nel testo della domanda (maiuscole/minuscole indifferenti); ognuna ha una breve indicazione in italiano di cosa segnala.
- **FR-003**: "Perché le altre no" MUST avere esattamente una riga per ogni opzione sbagliata (3 per le domande a risposta singola, 3 per le "Choose two") e ogni riga MUST nominare la confusione su cui conta il distrattore.
- **FR-004**: Il requisito reale MUST riportare il qualificatore della domanda quando presente (MOST cost-effective, LEAST operational overhead, MOST secure, highly available…), in inglese.
- **FR-005**: La spiegazione in parole semplici MUST essere in italiano, senza gergo non spiegato; quando un termine tecnico è necessario, è in inglese con la definizione in una frase.
- **FR-006**: La mini-lezione MUST NOT tradurre la domanda né le opzioni.
- **FR-007**: Ogni mini-lezione MUST collegare almeno la scheda del proprio argomento (controllo automatico); MUST collegare le flashcard dello stesso concetto quando esistono e la tabella dei servizi confondibili quando i distrattori ne fanno parte (regola di scrittura in `docs/QUESTION-GUIDE.md`, verificata in revisione, non dal controllo automatico).

**Contenuto — lezione per argomento**

- **FR-008**: Ognuno dei 22 argomenti MUST avere una lezione con: idea in una frase, analogia, spiegazione dello schema (se l'argomento ha uno schema), almeno un confronto tra servizi o una spiegazione del perché non serve, 3–8 regole d'esame, almeno 2 trappole tipiche, sintesi da memorizzare e almeno una fonte ufficiale AWS.
- **FR-009**: Le lezioni di argomento MUST riusare schemi, punti chiave, flashcard e pagine della dispensa già presenti, senza duplicarli né copiare testo della dispensa del corso.

**Contenuto — confronti**

- **FR-010**: Il sistema MUST offrire una raccolta di tabelle di confronto tra servizi confondibili; ogni riga ha servizio, cosa fa/osserva, domanda a cui risponde, keyword tipiche; ogni tabella ha una regola d'esame e almeno una fonte ufficiale.
- **FR-011**: Ogni confronto MUST essere raggiungibile dall'atlante e da ogni mini-lezione o lezione che lo cita.

**Fonti e qualità**

- **FR-012**: Ogni fatto delle lezioni (limiti, valori, comportamento dei servizi) MUST essere verificato sulla documentazione ufficiale AWS e rispettare la regola dei 3 mesi e il divieto di servizi dismessi come risposta; il materiale dell'utente (`AWS-EXAMPREP.txt`, file di esempio) è solo un modello di stile e struttura.
- **FR-013**: Il controllo automatico dei contenuti MUST verificare: sezioni obbligatorie presenti, keyword presenti nel testo della domanda, una riga per ogni opzione sbagliata riferita a un'opzione esistente, collegamenti verso argomenti, flashcard e confronti esistenti, fonti con URL ufficiali; MUST segnalare le mini-lezioni scritte per una versione precedente della domanda.
- **FR-014**: Il sistema MUST riportare la copertura (domande con mini-lezione / totale, per argomento) così che l'avanzamento dei blocchi sia misurabile.

**Comportamento nell'app**

- **FR-015**: La mini-lezione MUST comparire dopo "Verifica" in Pratica mirata e in Ripassa errori, e nella revisione di Esame e Sprint dopo la consegna; MUST NOT comparire durante un esame o uno Sprint in corso.
- **FR-016**: Una domanda senza mini-lezione MUST mostrare la spiegazione attuale e i collegamenti attuali, senza sezioni vuote.
- **FR-017**: Le righe dei distrattori MUST restare corrette con l'ordine delle opzioni mescolato (riferimento per contenuto, non per lettera).
- **FR-018**: Aprire un collegamento (argomento, confronto, flashcard) dalla mini-lezione MUST permettere di tornare alla stessa domanda con lo stato della sessione invariato.
- **FR-019**: L'interfaccia (titoli delle sezioni, pulsanti, messaggi) MUST essere in italiano; MUST rispettare mobile first: nessuno scroll orizzontale a 360 px, target di tocco ≥ 44 px, leggibilità in tema chiaro e scuro.
- **FR-020**: Lezioni, mini-lezioni e confronti MUST essere disponibili offline come il resto dell'app.
- **FR-021**: La funzione MUST NOT aggiungere né cambiare dati di progresso dell'utente (storico, errori, statistiche, flashcard, ripasso spaziato restano invariati; esporta/importa e sincronizzazione non cambiano formato).

**Rilascio a blocchi**

- **FR-022**: Il blocco 1 MUST includere: le 22 lezioni per argomento, le tabelle di confronto citate da esse e le mini-lezioni di almeno 110 domande (almeno 5 per argomento), scegliendo prima le domande i cui distrattori sono servizi confondibili e quelle degli argomenti con più domande (msg, s3, sec, iam, edge, db).
- **FR-023**: I blocchi successivi MUST aggiungere mini-lezioni finché tutte le domande della banca ne hanno una; le domande nuove aggiunte alla banca dopo questa spec MUST nascere con la loro mini-lezione.

**Glossario e FAQ**

- **FR-024**: L'app MUST offrire una sezione Glossario raggiungibile con un tocco da qualsiasi schermata tranne Esame e Sprint in corso, disponibile offline; uscendo, l'utente MUST ritrovare la schermata e lo stato di prima.
- **FR-025**: Ogni scheda servizio MUST avere le stesse sezioni nello stesso ordine: tipo (categoria, modello, ambito), sintesi in una riga, cosa ha, cosa non ha, funzionalità chiave (opzionale se il servizio non ne ha di rilevanti per l'esame), correlazioni, tips di ragionamento, almeno un mapping requisito → servizio → funzionalità, note (opzionali), fonti ufficiali.
- **FR-026**: Le correlazioni MUST avere un tipo tra: alternativa, complementare (si usa con), spesso confuso con, fa parte di; ognuna punta a una scheda esistente o a un servizio senza scheda mostrato come testo semplice.
- **FR-027**: La vista "Sintesi da memorizzare" MUST elencare la sintesi in una riga di ogni scheda e di ogni funzionalità chiave, raggruppata per categoria, allineata come nell'esempio dell'utente.
- **FR-028**: La FAQ MUST contenere domande di ragionamento con risposta breve (italiano) e i servizi collegati; ogni voce MUST collegare almeno una scheda o un confronto.
- **FR-029**: Il glossario MUST permettere ricerca testuale (nome del servizio, nome delle funzionalità, sintesi) e filtro per categoria e per argomento.
- **FR-030**: L'utente MUST poter esportare il glossario (tutto o i risultati filtrati) come file Markdown e come stampa/PDF; l'esportazione MUST funzionare offline e non includere dati personali.
- **FR-031**: I nomi dei servizi con scheda MUST essere collegabili da mini-lezioni, lezioni di argomento, confronti e FAQ; il collegamento apre la scheda nel pannello sovrapposto.
- **FR-032**: Lingua del glossario: nomi, tipo, sintesi, cosa ha, cosa non ha e funzionalità in inglese (termini d'esame); tips, mapping del requisito, note e FAQ in italiano con i termini AWS in inglese.
- **FR-033**: Il blocco 1 del glossario MUST coprire almeno i 40 servizi citati più spesso nelle domande della banca e almeno 20 voci FAQ; i blocchi successivi arrivano a tutti i servizi in scope citati nella banca.

### Key Entities

- **Mini-lezione**: legata a una domanda tramite il suo `id` stabile; contiene spiegazione semplice, keyword (testo + significato), requisito reale (qualificatore + vincoli nascosti), motivo della risposta giusta, una spiegazione per ogni opzione sbagliata (riferita al testo dell'opzione), regola d'esame, collegamenti (argomento, flashcard, confronti), fonti, data di aggiornamento.
- **Lezione di argomento**: una per ciascuno dei 22 argomenti esistenti; idea, analogia, spiegazione dello schema, confronti collegati, regole d'esame, trappole, sintesi, fonti.
- **Confronto (servizi confondibili)**: identificativo stabile, titolo, righe (servizio, cosa fa/osserva, domanda a cui risponde, keyword), regola d'esame, fonti; collegato da lezioni e mini-lezioni.
- **Collegamento**: riferimento da una lezione verso un argomento, una flashcard (`c-NNN`) o un confronto; deve sempre puntare a un elemento esistente.
- **Scheda servizio (voce di glossario)**: chiave stabile (mai cambiata né riusata); nome ufficiale, categoria, modello, ambito, sintesi, cosa ha, cosa non ha, funzionalità chiave (nome + sintesi + alias per la ricerca), correlazioni tipizzate, tips, mapping requisito → percorso, note, argomenti, confronti, fonti, stato (in uso / non per nuovi clienti).
- **Voce FAQ**: id stabile, domanda, risposta breve, schede e confronti collegati, argomenti.
- **Mapping requisito**: requisito (italiano) e percorso ordinato servizio → funzionalità → dettaglio (inglese), mostrato come albero.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: Alla fine del blocco 1, 22 argomenti su 22 hanno la lezione completa e almeno 110 domande (≥ 5 per argomento) hanno la mini-lezione.
- **SC-002**: Nel 100% delle mini-lezioni ogni opzione sbagliata ha la sua spiegazione e ogni keyword compare nel testo della domanda (verificato dal controllo dei contenuti, zero avvisi).
- **SC-003**: Dopo "Verifica" l'utente vede perché la propria risposta sbagliata è sbagliata senza lasciare la schermata della domanda; ogni collegamento della mini-lezione si apre con un tocco e il ritorno alla domanda richiede un tocco.
- **SC-004**: Il 100% dei collegamenti di lezioni e mini-lezioni punta a un argomento, una flashcard o un confronto esistente, e il 100% delle fonti sono pagine ufficiali AWS raggiungibili.
- **SC-005**: Zero fatti non verificati: ogni lezione e ogni confronto cita almeno una fonte ufficiale; nessuna risposta in contrasto con la regola dei 3 mesi.
- **SC-006**: Nessuna regressione: tutte le funzioni esistenti (esame, Sprint, pratica, ripasso errori, flashcard, progressi, sincronizzazione, offline) superano i controlli attuali; nessuno scroll orizzontale a 360 px in entrambi i temi.
- **SC-007**: La copertura delle mini-lezioni è visibile e cresce a ogni blocco fino al 100% delle domande della banca.
- **SC-008**: L'utente, su un campione di 10 domande mai viste con mini-lezione, sa indicare per ognuna keyword, qualificatore e motivo di scarto dei distrattori seguendo la struttura della lezione (verifica qualitativa con l'utente dopo il blocco 1).
- **SC-009**: Il glossario si apre con un tocco da home, atlante, pratica e ripasso errori; la scheda di un servizio si trova con la ricerca in meno di 10 secondi.
- **SC-010**: Il 100% delle schede ha tutte le sezioni obbligatorie e almeno una fonte ufficiale; il 100% delle correlazioni punta a schede esistenti o a testo semplice.
- **SC-011**: Blocco 1: ≥ 40 schede servizio e ≥ 20 voci FAQ; le schede coprono i servizi citati nelle risposte corrette di almeno l'80% delle domande della banca.
- **SC-012**: L'esportazione Markdown produce un file che si apre correttamente in un visualizzatore Markdown standard (titoli, blocchi `text`, alberi e tabelle intatti) e la stampa entra in pagine A4 senza testo tagliato.

## Assumptions

- L'utente e il team studiano soprattutto dal telefono; il volume di testo dopo ogni risposta va tenuto breve (mini-lezione leggibile in circa 1 minuto), il dettaglio va nella lezione di argomento e nei confronti.
- La spiegazione attuale in inglese (`explanation`) resta nella banca: serve come ripiego per le domande non ancora coperte e non viene cancellata.
- I 22 argomenti, gli schemi dell'atlante e le 128 flashcard esistenti sono la base dei collegamenti; si possono aggiungere flashcard o schemi nuovi solo se una lezione ne ha bisogno, con le regole già in vigore (id stabili, fonti).
- La traduzione tecnica della domanda e le flashcard "interne" alla lezione del file di esempio non vengono riprodotte: le prime per scelta di lingua, le seconde perché esistono già le flashcard dell'app.
- Le "domande simili", la spiegazione scritta dall'utente con autovalutazione e qualsiasi funzione che richieda nuovi dati di progresso sono fuori scope.
- I contenuti si scrivono a blocchi con lo stesso processo della banca (verifica sulle fonti, controllo automatico, revisione); la priorità del blocco 1 è definita in FR-022.
- L'esame dell'utente è a fine dicembre 2026: il blocco 1 deve essere utilizzabile il prima possibile, la copertura completa può arrivare dopo.
- La dispensa del corso resta citata solo per modulo e pagine; nessun testo della dispensa entra nelle lezioni.
