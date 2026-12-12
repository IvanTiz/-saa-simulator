# Feature Specification: Copertura della exam guide ufficiale SAA-C03

**Feature Branch**: `feature/exam-guide-coverage`

**Created**: 2026-12-12

**Status**: Draft

**Input**: User description: "verifica tutto il simulatore usando la guida a esame ufficiale https://docs.aws.amazon.com/it_it/aws-certification/latest/solutions-architect-associate-03/solutions-architect-associate-03.html se ti manca qualcosa dimmelo e creare una speckit-specify se serve" — **Aggiunta**: "usa sempre versione inglese".

## Contesto

Audit del 12/12/2026 (dettaglio e numeri in [`audit.md`](audit.md)) sulla **versione inglese** della exam guide: 4 domini (30/26/24/20), 14 task statement con elenchi "Knowledge of" e "Skills in", lista dei servizi in scope e out of scope, pagina dei nomi ufficiali dei servizi.

- **Conforme:** formato d'esame (65 domande, 130 min, soglia 720, 1 risposta su 4 e risposte multiple 2/5 e 3/6) e pesi dei domini (30,1 / 25,4 / 25,0 / 19,5).
- **Lacuna 1, struttura:** le domande non sono collegate ai task statement, quindi non si può misurare né praticare la copertura per task.
- **Lacuna 2, concetti:** 29 concetti citati dai task statement hanno 0–3 domande (per esempio shared responsibility model 0, pilot light 1, NAT instance vs NAT gateway 1, Requester Pays 1, Lambda memory 2).
- **Lacuna 3, servizi:** 8 servizi in scope non sono mai risposta giusta (AWS Auto Scaling, Managed Grafana, Proton, EKS Distro, Health Dashboard, Translate, Polly, CLI); altri 15 lo sono una sola volta; quasi tutti senza scheda del glossario né flashcard.

L'esame dell'utente è a **fine dicembre 2026**, cioè tra circa due settimane: le domande nuove sulle lacune hanno la priorità sulle funzioni dell'app.

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Domande sui concetti e servizi scoperti (Priority: P1)

Chi studia trova nella pratica, nell'esame e nel ripasso domande d'esame anche sui concetti e servizi che la guida cita e la banca copre poco: modello di responsabilità condivisa, strategie di DR, scelte di costo della rete (NAT), Requester Pays, dimensionamento della memoria Lambda, servizi gestiti di ML e di monitoraggio.

**Why this priority**: è il valore più diretto per l'esame tra due settimane: una domanda d'esame su un concetto mai praticato è un punto quasi certamente perso.

**Independent Test**: dopo l'aggiunta, il report di copertura (o il conteggio dell'audit) mostra ogni concetto della tabella 3 di `audit.md` con almeno 3 domande e ogni servizio in scope attivo della tabella 4 con almeno 1 risposta giusta; le domande nuove compaiono nella pratica dell'argomento collegato.

**Acceptance Scenarios**:

1. **Given** la banca dopo questa spec, **When** si contano le domande che hanno il concetto nel testo o nella risposta giusta, **Then** ogni concetto della tabella 3 dell'audit ne ha almeno 3.
2. **Given** un servizio della lista in scope inglese, attivo e aperto ai nuovi clienti, **When** si cercano le risposte giuste che lo usano, **Then** ce n'è almeno una, oppure il servizio compare in un elenco di eccezioni motivato.
3. **Given** una domanda nuova, **When** la si apre in pratica e si risponde, **Then** ha spiegazione in inglese con fonti AWS ufficiali, tipo e qualificatore, e la sua mini-lezione in italiano.
4. **Given** un servizio dismesso o chiuso ai nuovi clienti (per esempio Data Pipeline), **When** compare in una domanda nuova, **Then** è solo un distrattore plausibile e mai la risposta giusta.

---

### User Story 2 - Ogni domanda collegata al suo task statement (Priority: P2)

Chi mantiene la banca vede per ogni domanda il task statement della guida (per esempio "2.2 Design highly available and/or fault-tolerant architectures") e un report che dice quante domande ha ogni task e quali concetti e servizi della guida restano sotto soglia.

**Why this priority**: rende la copertura misurabile e permanente: ogni blocco di domande futuro si controlla contro la guida invece che a intuito.

**Independent Test**: la validazione rifiuta una domanda senza task o con un task di un dominio diverso dal suo; il report di copertura elenca i 14 task con il loro numero di domande e le soglie mancate.

**Acceptance Scenarios**:

1. **Given** una domanda di dominio 2, **When** le si assegna il task "3.1", **Then** la validazione dà errore (il task deve appartenere al dominio della domanda).
2. **Given** la banca completa, **When** si esegue la validazione, **Then** ogni domanda ha un task e il report mostra la distribuzione sui 14 task.
3. **Given** un task con meno domande della soglia minima, **When** si esegue la validazione, **Then** compare un avviso con il nome del task.

---

### User Story 3 - Pratica e prontezza per task statement (Priority: P2)

Chi studia, dal telefono, sceglie un task statement (con il titolo ufficiale in inglese) e fa pratica solo su quello; nel pannello "Pronto all'esame?" vede per ogni task la percentuale di giuste e quante domande ha già visto, e il task più debole viene proposto nel piano del giorno.

**Why this priority**: la guida ragiona per task; l'utente vede dove è debole con la stessa granularità dell'esame. Dipende dalla User Story 2.

**Independent Test**: aprire la pratica per task, scegliere "4.4", rispondere: tutte le domande proposte hanno task 4.4; il pannello di prontezza mostra la riga del task aggiornata.

**Acceptance Scenarios**:

1. **Given** la schermata iniziale, **When** si sceglie la pratica per task e il task "3.5", **Then** tutte le domande proposte hanno quel task.
2. **Given** risposte date su più task, **When** si apre "Pronto all'esame?", **Then** ogni task mostra percentuale di giuste e domande viste, e il task più debole (con un minimo di risposte) è evidenziato.
3. **Given** un viewport di 360 px in tema chiaro e scuro, **When** si usa la scelta del task e il pannello, **Then** non c'è scroll orizzontale e i controlli toccabili sono almeno 44 px.
4. **Given** un esame o uno Sprint in corso, **When** si cerca la pratica per task, **Then** non è raggiungibile finché l'esame non è consegnato o abbandonato.

---

### User Story 4 - Glossario e flashcard per i servizi in scope mancanti (Priority: P3)

Chi studia trova una scheda del glossario e almeno una flashcard (requisito → servizio) per ogni servizio in scope attivo che oggi non le ha (per esempio Polly, Translate, Managed Grafana, Health Dashboard, Firewall Manager, Client VPN, Detective).

**Why this priority**: aiuta a riconoscere i servizi "minori" nelle opzioni, ma pesa meno delle domande.

**Independent Test**: per ogni servizio della tabella 4 dell'audit, attivo, esiste una scheda del glossario e almeno una flashcard; la validazione dei dati resta senza errori né avvisi.

**Acceptance Scenarios**:

1. **Given** il glossario, **When** si cerca "Polly", **Then** c'è la scheda con fatti verificati, relazioni e fonti AWS.
2. **Given** le flashcard, **When** si filtra per i servizi aggiunti, **Then** ciascuno ha almeno una carta.

---

### Edge Cases

- Una domanda che tocca due task (per esempio sicurezza e costo): si assegna il task della **richiesta principale** della domanda, cioè quello che decide la risposta giusta.
- La guida inglese cambia dopo l'audit (servizi aggiunti o tolti): il report di copertura usa un elenco della guida con la data di lettura, aggiornabile in un solo punto.
- Un servizio è in scope nella guida ma dismesso, chiuso ai nuovi clienti o non più venduto da AWS (Data Pipeline, Snow Family, Application Discovery Service, VMware Cloud on AWS, eventualmente Proton): finisce nell'elenco di eccezioni con il motivo, non serve una risposta giusta.
- Una novità AWS con meno di 3 mesi di disponibilità generale prima dell'esame: solo nota nella spiegazione (regola dei 3 mesi).
- Un utente con progressi salvati prima della spec: le statistiche per task si calcolano dalle risposte già registrate per id, senza migrazione e senza perdere dati.
- Un task con pochissime risposte date: non viene indicato come "più debole" finché non raggiunge un minimo di risposte.

## Requirements *(mandatory)*

### Functional Requirements

- **FR-001**: La banca MUST ricevere un blocco di domande nuove e originali (id dal prossimo libero, oggi `q-0925`) che porti ogni concetto della tabella 3 di `audit.md` ad almeno 3 domande (testo o risposta giusta).
- **FR-002**: Ogni servizio della lista in scope inglese, attivo e aperto ai nuovi clienti, MUST essere risposta giusta di almeno 1 domanda; i servizi esclusi MUST stare in un elenco di eccezioni con il motivo (dismesso, chiuso ai nuovi clienti, non venduto da AWS, out of scope di fatto).
- **FR-003**: Prima di scrivere su AWS Proton, Amazon EKS Distro e ogni servizio della tabella 4, lo stato (attivo, chiuso ai nuovi clienti, dismesso) MUST essere verificato sulla documentazione AWS e registrato in `audit.md`.
- **FR-004**: Ogni domanda nuova MUST rispettare le regole del progetto: inglese con i termini ufficiali AWS e i nomi brevi della pagina "service mentions", fatti verificati su docs.aws.amazon.com o aws.amazon.com, regola dei 3 mesi, tipo e qualificatore coerenti, risposte multiple 2/5 o 3/6, mini-lezione in italiano, controllo di originalità superato, nessun testo da materiale di terzi.
- **FR-005**: I pesi dei domini MUST restare entro ±2 punti da 30/26/24/20 dopo il blocco nuovo.
- **FR-006**: Ogni domanda MUST avere un task statement (uno dei 14), coerente con il suo dominio; la validazione MUST dare errore se manca o se appartiene a un altro dominio.
- **FR-007**: L'assegnazione del task alle 724 domande esistenti MUST essere proposta da regole ripetibili (come per tipo e qualificatore) e rivista; cambiare il task non cambia id, risposte, dominio né argomento.
- **FR-008**: La validazione MUST mostrare un report di copertura: domande per task, concetti della guida sotto soglia (≥ 3 domande), servizi in scope attivi senza risposta giusta; con soglie mancate MUST dare un avviso.
- **FR-009**: L'elenco di task, concetti e servizi della guida usato dal report MUST indicare l'URL inglese e la data di lettura, e stare in un solo punto.
- **FR-010**: L'app MUST offrire la pratica per task statement (titolo ufficiale in inglese, interfaccia in italiano), non raggiungibile durante un esame o uno Sprint in corso.
- **FR-011**: Il pannello "Pronto all'esame?" MUST mostrare per ogni task la percentuale di giuste e le domande viste, ed evidenziare il task più debole con un minimo di risposte; il piano del giorno MAY proporre la pratica su quel task.
- **FR-012**: Le statistiche per task MUST derivare dai dati utente già esistenti (risposte salvate per id), senza nuove chiavi obbligatorie e senza rompere esporta/importa progressi e sincronizzazione.
- **FR-013**: Ogni servizio della tabella 4, attivo, MUST avere una scheda del glossario (stesso schema delle esistenti) e almeno una flashcard requisito → servizio.
- **FR-014**: L'interfaccia MUST restare mobile first: nessuno scroll orizzontale a 360 px, controlli toccabili ≥ 44 px, temi chiaro e scuro leggibili.
- **FR-015**: Le fonti MUST essere sempre la versione inglese della guida e della documentazione AWS.

### Key Entities

- **Task statement**: uno dei 14 della guida; codice ("2.2"), dominio, titolo ufficiale in inglese.
- **Concetto della guida**: voce degli elenchi "Knowledge of" o "Skills in" scelta come controllabile; task, nome, criterio di riconoscimento, soglia (3 domande).
- **Servizio in scope**: nome ufficiale dalla lista inglese, categoria, stato (attivo o eccezione con motivo).
- **Domanda**: come oggi, più il task statement.
- **Statistica per task (utente)**: risposte giuste e date per task, calcolata dai dati esistenti.

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: 100% dei concetti della tabella 3 di `audit.md` con almeno 3 domande (oggi 0 su 29).
- **SC-002**: 100% dei servizi in scope attivi con almeno 1 risposta giusta o con un'eccezione motivata (oggi 8 servizi a zero).
- **SC-003**: 100% delle domande con un task statement coerente con il dominio; ognuno dei 14 task con almeno 15 domande.
- **SC-004**: pesi dei domini entro ±2 da 30/26/24/20 dopo il blocco nuovo.
- **SC-005**: dal telefono, l'utente avvia la pratica su un task in al massimo 3 tocchi dalla schermata iniziale.
- **SC-006**: nel pannello di prontezza l'utente vede il suo task più debole senza scorrere oltre una schermata a 360 px.
- **SC-007**: validazione dei dati OK senza avvisi e tutti i test automatici esistenti più quelli nuovi verdi.

## Assumptions

- Il blocco nuovo è di circa **40–50 domande** (circa una o due per concetto o servizio scoperto); se serve per i pesi dei domini, si bilancia con concetti del dominio meno rappresentato.
- La soglia di 3 domande per concetto e di 15 per task è un minimo di copertura, non un obiettivo di pesi: la guida non dà pesi per task.
- La guida è "non-exhaustive": il report misura la copertura di ciò che la guida nomina, non dell'intero esame.
- Il conteggio dei concetti usa criteri di parole chiave e sinonimi rivisti a mano; un falso positivo o negativo si corregge nei criteri, non forzando le domande.
- Le domande della spec 025 (`q-0901`–`q-0924`) ricevono il task come le altre.
- Ordine consigliato, data la scadenza: User Story 1 subito (anche con rilascio intermedio), poi 2, 3 e 4.
- Dati di terzi (set commerciali, dispensa del corso): solo analisi, come da regole del progetto.
