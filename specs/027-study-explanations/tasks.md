---
description: "Task list for spec 027 — Spiegazione di studio completa e pulizia dei servizi fuori scope"
---

# Tasks: Spiegazione di studio completa e pulizia dei servizi fuori scope

**Input**: documenti di progetto in `specs/027-study-explanations/`.

**Prerequisites**: plan.md, spec.md, research.md, data-model.md, contracts/ui.md, quickstart.md.

**Tests**: richiesti da CLAUDE.md e quickstart.md.
- Nuovo: `tests/study_expl_test.py`.
- Aggiornato: `tests/pwa_test.py`.
- Tutti gli altri test devono restare verdi.

**Organization**: una fase per user story, ordinate per scadenza d'esame:
1. US1: banca pulita e verificata (P1);
2. US2: dominio, pilastro e pattern (P1);
3. US4 e infrastruttura di US3: controlli, rendering e prime spiegazioni;
4. US3: contenuti a blocchi per argomento.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: parallelizzabile (file diversi, nessuna dipendenza da task incompiuti).
- **[Story]**:
  - US1: fuori scope e verifica;
  - US2: classificazione e pattern;
  - US3: spiegazione di studio;
  - US4: controlli e avanzamento.

## Regole comuni (task di contenuto)

**Fonti**
- Solo la versione **inglese** della exam guide e della documentazione AWS (docs.aws.amazon.com, aws.amazon.com).
- Regola dei 3 mesi.
- Mai come soluzione raccomandata un servizio in `RETIRED`, un'eccezione o una voce di `outscope` di `guide.json`.

**Domande sostitutive**
- Scritte secondo `docs/QUESTION-GUIDE.md`, con `kind`, `qual`, `task` e `pat`.
- Mini-lezione in `public/learn.json`.
- `tools/originality.py` → OK. Nessun testo di terzi.

**Spiegazioni**
- Formato data-model.md §3 (StudyExplanation.*).
- Testo in italiano. Keyword, regole e sintesi con i termini AWS inglesi.
- Opzioni citate **solo** con segnaposto `{i}`.
- Nessuna flashcard.
- Si scrive solo su domande già verificate (research R3).

**Dopo ogni task di contenuto**
- `python3 tools/validate.py` → OK senza WARN.
- `python3 tools/study_stamp.py` e `python3 tools/lesson_stamp.py` → 0 da rileggere.
- `python3 tools/check_refs.py` sui refs nuovi.
- Un commit per task.

---

## Phase 1: Setup

- [X] T001 Aggiungere `outscope` a `public/guide.json` seguendo data-model.md §1 (Outscope.url, Outscope.read, Outscope.items[].name/cat/re/note).
  - Includere tutte le voci della pagina inglese `saa-03-out-of-scope-services.html` letta il 2026-12-12, più Kendra con `note`.
  - Usare le regex strette di research R1.
- [X] T002 [P] Creare `public/study/index.json` vuoto, `{"n": 0, "ids": []}`, secondo data-model.md §4.
- [X] T003 [P] Creare `specs/027-study-explanations/verification.md` con l'intestazione e una sezione vuota per ognuno dei 22 argomenti (data-model.md §5).

---

## Phase 2: Foundational (blocking)

- [X] T004 In `tools/guide_check.py` validare `outscope` secondo data-model.md §1:
  - campi obbligatori;
  - nomi unici;
  - regex compilabili;
  - nessun nome in comune con `services`.

  Segnalare le corrispondenze di research R1:
  - risposta giusta → ERROR;
  - distrattore o testo della domanda → WARN.

  Durante la fase 3 tenere le corrispondenze come righe informative dietro il flag `OUTSCOPE_STRICT = False`. A T011 il flag passa a `True`.
- [X] T005 In `tools/validate.py` accettare il campo facoltativo `pat` delle domande (data-model.md §2, Question.pat):
  - lista di 1–2 id esistenti in `learn.json.patterns`, senza duplicati;
  - stampare la riga informativa `pattern: N/total` (avviso sotto l'80% dietro `PAT_WARN = False`).

**Checkpoint**: `validate.py` → OK; il report elenca le 6 risposte e i 5 distrattori fuori scope.

---

## Phase 3: User Story 1 - Banca verificata e solo servizi in scope (Priority: P1) 🎯 MVP

**Goal**: nessun servizio fuori scope nella banca; ogni domanda verificata, con esito registrato.

**Independent Test**:
- la validazione con `OUTSCOPE_STRICT = True` stampa OK senza WARN;
- `verification.md` ha un esito per ogni domanda;
- l'app gira senza errori con progressi che contengono id cancellati.

### Test per User Story 1

- [X] T006 [P] [US1] Creare `tests/study_expl_test.py` con lo scenario 9 di quickstart.md:
  - precaricare `saa_wrong`, `saa_q` e un esame salvato con `q-0518`;
  - controllare che non ci siano errori di pagina, che il ripasso non proponga `q-0518` e che l'esame salvato non venga ripreso.
  - Il test deve fallire finché `q-0518` esiste.

### Implementazione per User Story 1

- [X] T007 [US1] Scrivere 3 domande sostitutive in `public/bank.json` dal prossimo id libero (`q-0965`…), secondo research R2:
  - q-0155 → ricostruzione dello stack di DR con CloudFormation;
  - q-0212 → Service Catalog con prodotti CloudFormation approvati;
  - q-0363 → comunicazione tra microservizi senza Cloud Map.

  Ognuna con stesso dominio, task e argomento della domanda che sostituisce, con `kind`/`qual`/`task` e la mini-lezione in `public/learn.json`. Eseguire originality e check_refs.
- [X] T008 [US1] Scrivere altre 3 domande sostitutive in `public/bank.json`, secondo research R2:
  - q-0378 → static stability su più AZ;
  - q-0518 → SageMaker AI o Comprehend;
  - q-0519 → OpenSearch Service con Textract.

  Stesse regole di T007.
- [X] T009 [US1] Cancellare q-0155, q-0212, q-0363, q-0378, q-0518 e q-0519 da `public/bank.json` e le loro mini-lezioni da `public/learn.json`:
  - verificare che nessun pattern, FAQ, confronto, caso di laboratorio o test li citi per id (aggiornare dove serve);
  - annotarli in `verification.md` come `sostituita` con l'id nuovo.
- [X] T010 [US1] Sostituire i distrattori fuori scope con distrattori in scope plausibili, in `public/bank.json`:

  | Domanda | Distrattore |
  |---|---|
  | q-0213 | Lightsail |
  | q-0272 | CDK |
  | q-0485 | Kendra |
  | q-0906 | CodeArtifact |
  | q-0907 | CodeDeploy |

  - Aggiornare le voci `no` delle mini-lezioni, poi eseguire `lesson_stamp.py` sugli id.
  - Eseguire `compare_bank.py main`: OK sulle domande rimaste.
- [X] T011 [US1] Impostare `OUTSCOPE_STRICT = True` in `tools/guide_check.py`. Poi eseguire `validate.py` (OK senza WARN) e `tests/study_expl_test.py` (scenario 9 verde). → **rilascio possibile** con il sì dell'utente.
- [X] T012 [US1] Verificare i domini 1, che sono i più pesanti: `sec` (48), `iam` (47), `sgnacl` (16), `conn` (33).
  - Procedura di research R3: dump senza risposte nello scratchpad, mie risposte, confronto con uno script.
  - Ogni disaccordo si risolve sulla doc AWS inglese, con correzione o conferma e fonte.
  - Registrare tutto in `verification.md`.
  - Correggere in `public/bank.json` e nelle mini-lezioni, poi eseguire `compare_bank.py` e `lesson_stamp.py`.
- [X] T013 [US1] Verificare `msg` (72), `dr` (25), `elb` (38), `infra` (11) e `iac` (16), con le stesse regole di T012.
- [X] T014 [US1] Verificare `s3` (65), `files` (41) ed `ebs` (19), con le stesse regole di T012.
- [X] T015 [US1] Verificare `db` (47), `ddb` (36) e `data` (43), con le stesse regole di T012.
- [X] T016 [US1] Verificare `edge` (40), `ec2` (39), `cont` (23) e `vpc` (28), con le stesse regole di T012.
- [X] T017 [US1] Verificare `mon` (36), `cost` (27) e `wa` (14), con le stesse regole di T012. Poi controllare che `verification.md` abbia un esito per ogni id di `bank.json` (piccolo controllo con uno script). → **rilascio possibile**

**Checkpoint**: US1 completa. SC-001 e SC-002 sono soddisfatti.

---

## Phase 4: User Story 2 - Capire la domanda: dominio, pilastro e pattern (Priority: P1)

**Goal**: dopo ogni risposta si vedono dominio, pilastro e task. Almeno l'80% delle domande mostra anche il pattern d'esame.

**Independent Test**: si risponde a una domanda con `pat`, si leggono la riga di classificazione e il chip, e il chip apre la scheda giusta. `validate.py` con `PAT_WARN = True` → OK.

### Test per User Story 2

- [X] T018 [P] [US2] Aggiungere a `tests/study_expl_test.py` lo scenario 1 di quickstart.md:
  - riga `Dominio N · Pilastro · Task`;
  - chip ≥ 44 px che apre la scheda del pattern;
  - 360 px e temi chiaro e scuro.

### Implementazione per User Story 2

- [X] T019 [US2] Creare `tools/patterns.py --propose` secondo research R5:
  - il punteggio somma la sovrapposizione tra `svc` del pattern e `gl` della mini-lezione, tra `cmp` e `cmp`, e tra le parole di `req` e il testo della domanda;
  - stampare i primi 2 candidati per ogni domanda senza `pat`, con il punteggio;
  - stampare l'elenco delle domande senza candidati sopra la soglia.
- [X] T020 [US2] Aggiungere pattern nuovi (`p-050`…) in `public/learn.json` per i gruppi di domande senza candidati:
  - regole della spec 023/025: `group`, `req` e `arch` in inglese, `trap` in italiano, `svc`, `cmp` e `refs` verificati;
  - nessun `origin` (sono originali);
  - eseguire check_refs.
- [X] T021 [US2] Assegnare `pat` a tutte le domande in `public/bank.json` (data-model.md §2, Question.pat): proposte di T019, riviste a mano per argomento. Obiettivo ≥ 80%; il resto rimane senza `pat` (caso limite della spec). Eseguire `compare_bank.py main`.
- [X] T022 [US2] In `public/app.js` aggiungere la riga di classificazione `.cls` in `expHTML` (contracts/ui.md §1):
  - pilastro calcolato dal dominio (research R4);
  - `title` con i titoli inglesi di dominio e task da `DN` e da `guide.json`;
  - un chip `data-sh="pat:{id}"` per ogni pattern, che compare anche quando `learn.json` arriva dopo (hook di `setLearn`).
- [X] T023 [US2] In `public/learn.js` e `public/app.js` aggiungere il tipo di foglio `pat:{id}` in `sheetFor`, che mostra la scheda di un solo pattern riusando il markup di `patListHTML`.
- [X] T024 [P] [US2] In `public/styles.css` aggiungere gli stili `.cls` e `.chip`:
  - chip ≥ 44 px, testo che va a capo, nessuno scroll a 360 px;
  - colori con `light-dark()` e fallback `@supports not`.
- [X] T025 [US2] Impostare `PAT_WARN = True` in `tools/validate.py`. Poi eseguire `validate.py`, `tests/study_expl_test.py`, `tests/smoke_test.py` e `tests/lesson_test.py`. → **rilascio possibile**

**Checkpoint**: US2 completa. SC-003 è soddisfatto.

---

## Phase 5: User Story 4 - Controlli e avanzamento (Priority: P3, prerequisito dei contenuti di US3)

**Goal**: ogni spiegazione viene validata, misurata e protetta dai cambi della domanda.

**Independent Test**: le prove negative di quickstart.md danno ERROR. `validate.py` stampa `study: N/total`, con il dettaglio per argomento.

- [X] T026 [US4] Creare `tools/study_check.py`, che controlla tutte le regole di data-model.md §3:
  - StudyExplanation.id/h/updated/diff/main/topics/tr/ok/an/rules/tree/traps/refs/sum;
  - chiavi vietate;
  - segnaposto;
  - lunghezze;
  - coerenza con l'indice (data-model.md §4, StudyIndex.ids/n).

  Con `--index` rigenera `public/study/index.json`. Chiamarlo da `tools/validate.py`. Le domande da `q-0965` in poi senza spiegazione danno ERROR (FR-020).
- [X] T027 [P] [US4] Creare `tools/study_stamp.py` sul modello di `tools/lesson_stamp.py`:
  - impronta di domanda, opzioni e risposte (StudyExplanation.h);
  - senza argomenti elenca le spiegazioni da rileggere;
  - con gli id le marca come rilette e aggiorna `updated`.
- [X] T028 [P] [US4] Estendere `tools/check_refs.py` ai `refs` di `public/study/*.json`, letti come StudyExplanation.refs[][0].
- [X] T029 [US4] Eseguire le prove negative di quickstart.md su una copia dei dati: tutte devono dare il risultato atteso. Annotare l'esito in un commento del commit.

**Checkpoint**: gli strumenti sono pronti. Si possono scrivere spiegazioni senza rischio di formato.

---

## Phase 6: User Story 3 - Spiegazione di studio: infrastruttura e prime spiegazioni (Priority: P2)

**Goal**: il pulsante "Spiegazione di studio" apre la spiegazione completa con lettere coerenti, verdetto sulla risposta data e layout mobile, anche offline dopo la prima apertura.

**Independent Test**: gli scenari 2–8 di quickstart.md in `tests/study_expl_test.py` sono verdi.

### Test per User Story 3

- [X] T030 [P] [US3] Aggiungere a `tests/study_expl_test.py` gli scenari 2–8 di quickstart.md:
  - risposta sbagliata con lettere mescolate;
  - risposta giusta;
  - risposta multipla;
  - layout a 360 px con tutte le sezioni aperte;
  - offline;
  - domanda senza spiegazione;
  - blocco durante l'esame e disponibilità nella revisione.

  Il test sceglie le domande leggendo `study/index.json`.

### Implementazione per User Story 3

- [X] T031 [US3] Creare `public/study.js` con `studyHTML(q, it, S, L)` secondo contracts/ui.md §3:
  - intestazione e verdetto, anche per risposte multiple e mancanti;
  - sezioni in `<details>` numerate 1, 2, 3.1–3.9, 5, 6, 7 e sintesi, senza la 4;
  - segnaposto `{i}` resi come lettere della sessione;
  - 3.6 e 3.7 nell'ordine della sessione;
  - 3.8 aperta sull'opzione scelta quando è sbagliata;
  - tabelle in `.tw`, schemi in `<pre>`.

  Riusare `md()` ed `esc` di `learn.js`.
- [X] T032 [US3] In `public/app.js` collegare la spiegazione all'app (contracts/ui.md §2):
  - caricare `study/index.json` insieme a `learn.json`, senza ritardare l'avvio;
  - mostrare il pulsante `data-study` sotto la mini-lezione quando l'id è nell'indice;
  - al tocco: foglio con "Caricamento…", poi `import("./study.js")` e `fetch("study/{id}.json")`, con cache `STUDY[id]`;
  - messaggi d'errore offline o generici;
  - pulsante assente prima della consegna (`locked()`); presente nella revisione dell'esame.
- [X] T033 [P] [US3] In `public/styles.css` aggiungere gli stili del foglio della spiegazione:
  - `.tw{overflow-x:auto}`, `pre` scorrevole, `summary` ≥ 44 px;
  - verdetto con `--ok`/`--bad`;
  - evidenza della 3.8;
  - nessuno scroll orizzontale della pagina a 360 px;
  - temi chiaro e scuro con fallback.
- [X] T034 [US3] In `public/sw.js` aggiungere `study.js` e `study/index.json` a `SHELL` e passare `VERSION` a `saa-v8`. Aggiornare `tests/pwa_test.py` per le nuove voci di SHELL.
- [X] T035 [US3] Scrivere le spiegazioni di studio delle 6 domande sostitutive (obbligatorie, FR-020) in `public/study/` con lo scrittore a blocchi dello scratchpad (research R10). Poi `study_check.py --index`, `study_stamp.py` e check_refs.
- [X] T036 [US3] Scrivere le spiegazioni di `elb` (38), argomento già verificato in T013, per avere un blocco completo su cui provare l'app. Poi eseguire `tests/study_expl_test.py` (tutti gli scenari), `smoke_test.py`, `lesson_test.py`, `exam_test.py` e `pwa_test.py`.
- [X] T037 [US3] Prova a mano a 360 px in Chromium e WebKit, temi chiaro e scuro: tre spiegazioni (una giusta, una sbagliata, una multipla), con screenshot. Correggere i problemi di layout. → **rilascio possibile** con il sì dell'utente.

**Checkpoint**: la spiegazione di studio funziona. Da qui in poi si aggiungono solo contenuti.

---

## Phase 6b: Diagrammi dei pattern con icone AWS (richiesta dell'utente, 13/12/2026)

**Goal**: ogni pattern d'esame ha un diagramma di architettura con le icone AWS, mostrato nella spiegazione di studio e nel foglio del pattern. Strumento scelto dall'utente: libreria Python `diagrams` (MIT) con Graphviz, la stessa della skill `aws-diagram`. Uno per pattern, PNG verticale per il telefono. Le icone AWS si usano secondo la pagina AWS Architecture Icons ("to create architecture diagrams").

- [X] T060 Test prima: in `tests/study_expl_test.py` uno scenario che apre la spiegazione di una domanda con `pat` e verifica che l'immagine `diagrams/p-NNN.png` sia caricata (naturalWidth > 0), con `alt`, senza scroll orizzontale a 360 px; lo stesso nel foglio "Pattern d'esame".
- [X] T061 `tools/pattern_diagrams.py`: un diagramma scritto a mano per ognuno dei 149 pattern (dall'`arch` di `learn.json`), PNG in `public/diagrams/p-NNN.png`; senza argomenti rigenera tutto, con id solo quelli. Graphviz da `C:\Program Files\Graphviz\bin` o dal PATH.
- [X] T062 Controllo in `tools/learn_check.py`: ERROR se un pattern non ha `public/diagrams/<id>.png`, WARN se un PNG supera 200 KB o non corrisponde a nessun pattern.
- [X] T063 App: `study.js` mostra il diagramma del primo pattern della domanda nella sezione dello schema (lo schema ASCII resta sotto, chiuso); `learn.js` lo mostra nel foglio del pattern. Immagini con `loading="lazy"`, `alt` dal campo `req`, sfondo bianco anche nel tema scuro (`.dgimg`).
- [X] T064 Revisione dei `refs` dei pattern `origin: "mit-saa-c03"` (p-037 puntava a Flow Logs e classi di storage) con `check_refs.py`.
- [X] T065 Crediti: provenienza delle icone (AWS Architecture Icons tramite `diagrams`, MIT) in `CREDITS.md` e `public/credits.txt`; `CLAUDE.md` (struttura, comando, regola).
- [X] T066 Suite: `validate.py`, `study_expl_test.py`, `smoke_test.py`, `lesson_test.py`, `pwa_test.py`; screenshot a 360 px chiaro e scuro. Commit.

---

## Phase 7: User Story 3 - Contenuti a blocchi per argomento (Priority: P2)

**Goal**: spiegazione completa per il 100% delle domande (SC-004).

Ogni task segue le regole comuni. Ogni argomento deve essere già verificato in US1, si chiude con un commit e un rilascio periodico con il sì dell'utente, e aggiorna la riga di avanzamento nella memoria. L'ordine è quello di research R10: domini 1 e 2 prima, poi 3, poi 4.

- [X] T038 [US3] Spiegazioni di `sec` (48), in `public/study/`.
- [X] T039 [US3] Spiegazioni di `iam` (47), in `public/study/`.
- [X] T040 [US3] Spiegazioni di `sgnacl` (16) e `conn` (33), in `public/study/`.
- [X] T041 [US3] Spiegazioni di `msg`, prima metà (36), in `public/study/`.
- [X] T042 [US3] Spiegazioni di `msg`, seconda metà (36), in `public/study/`.
- [X] T043 [US3] Spiegazioni di `dr` (25), `infra` (11) e `iac` (16), in `public/study/`.
- [X] T044 [US3] Spiegazioni di `db` (47), in `public/study/`.
- [X] T045 [US3] Spiegazioni di `ddb` (36), in `public/study/`.
- [X] T046 [US3] Spiegazioni di `s3`, prima metà (33), in `public/study/`.
- [X] T047 [US3] Spiegazioni di `s3`, seconda metà (32), in `public/study/`.
- [X] T048 [US3] Spiegazioni di `files` (41), in `public/study/`.
- [X] T049 [US3] Spiegazioni di `data` (43), in `public/study/`.
- [X] T050 [US3] Spiegazioni di `edge` (40), in `public/study/`.
- [ ] T051 [US3] Spiegazioni di `ec2` (39), in `public/study/`.
- [ ] T052 [US3] Spiegazioni di `cont` (23) ed `ebs` (19), in `public/study/`.
- [ ] T053 [US3] Spiegazioni di `vpc` (28), in `public/study/`.
- [ ] T054 [US3] Spiegazioni di `mon` (36), in `public/study/`.
- [ ] T055 [US3] Spiegazioni di `cost` (27) e `wa` (14), in `public/study/`.

**Checkpoint**: `validate.py` stampa `study: total/total`.

---

## Phase 8: Polish & Cross-Cutting Concerns

- [ ] T056 Rendere obbligatoria la spiegazione per tutte le domande in `tools/study_check.py` (ERROR se manca), a contenuti completi.
- [ ] T057 [P] Aggiornare `CLAUDE.md`:
  - struttura: `study/`, `study.js` e i 3 strumenti nuovi;
  - comandi: `study_check`, `study_stamp`, `patterns`, `study_expl_test`;
  - deroga alla regola sulla lingua (traduzione solo nella spiegazione);
  - regola sul fuori scope (`outscope` in `guide.json`; AWS CDK fuori scope);
  - campo `pat`.
- [ ] T058 [P] Aggiornare `docs/SPEC.md` (spiegazione di studio, classificazione, pattern) e `docs/QUESTION-GUIDE.md` (come si scrive una spiegazione di studio: sezioni, segnaposto, lunghezze, `pat`).
- [ ] T059 Eseguire la suite completa di CLAUDE.md più `tests/study_expl_test.py`, poi `study_stamp.py`, `lesson_stamp.py` e `check_refs.py`. Fare la prova a mano: esame completo e ripasso di un argomento. Commit, poi chiedere all'utente se fare merge e push.

---

## Dependencies & Execution Order

### Dipendenze tra le fasi

1. **Setup (T001–T003)** prima di tutto.
2. **Foundational (T004–T005)** dipende dal Setup e blocca US1 e US2.
3. **US1** dipende da Foundational:
   - T007–T010 vengono prima di T011;
   - T012–T017 si fanno in qualsiasi ordine dopo T011.
4. **US2** dipende da Foundational. Si può fare dopo T011, anche prima della fine della verifica (T012–T017), ma T021 rilegge le domande: meglio dopo le correzioni dell'argomento.
5. **US4 (T026–T029)** dipende da Foundational ed è indipendente da US2.
6. **US3 infrastruttura (T030–T037)** dipende da US4 (formato e controlli) e da T013 per `elb` verificato.
7. **US3 contenuti (T038–T055)** dipende da T037 e dalla verifica dell'argomento corrispondente in US1.
8. **Polish (T056–T059)** a contenuti completi. T057 e T058 si possono anticipare a ogni rilascio.

### Dentro ogni story

- Prima il test, che deve fallire, poi l'implementazione.
- Prima gli strumenti, poi i dati, poi l'app.
- Un commit per task. Rilascio con il sì dell'utente ai checkpoint segnati.

### Opportunità di parallelismo

- T002 e T003 in parallelo dopo T001.
- T006, T018 e T030 (scenari di test) sono nello stesso file: scrivere in ordine, ma ognuno è indipendente dagli altri task di dati.
- T024 e T033 (CSS) in parallelo con il codice JS della stessa story.
- T027 e T028 in parallelo con T026.
- Tra i task di contenuto (T012–T017 e T038–T055) nessun parallelismo reale: un solo autore e file condivisi (`bank.json`, `verification.md`).

## Parallel Example: User Story 4

```text
Task: "T027 [US4] tools/study_stamp.py"
Task: "T028 [US4] check_refs.py su public/study/*.json"
(T026 tools/study_check.py in sequenza, perché validate.py lo chiama)
```

## Implementation Strategy

### MVP (US1-a)

1. T001–T011: niente più servizi fuori scope, e le 6 sostitute con mini-lezione.
2. **Stop e rilascio** con il sì dell'utente: il valore per l'esame è immediato.

### Consegna incrementale

1. Verifica per argomento (T012–T017), con un rilascio alla fine.
2. US2 (T018–T025): classificazione e pattern su tutte le domande. → rilascio, raggiunto l'obiettivo "capire la domanda".
3. US4 e infrastruttura di US3 (T026–T037), con 6 sostitute ed `elb`. → rilascio.
4. Contenuti T038–T055 a blocchi, uno o due argomenti per sessione, con rilasci periodici.
5. Polish (T056–T059).

### Nota sulla scadenza

L'esame è a fine dicembre 2026. Se il tempo non basta per le 764 spiegazioni, l'app funziona comunque: le domande senza spiegazione mostrano la mini-lezione (FR-016). L'ordine dei contenuti segue il peso dei domini e gli errori dell'utente.
