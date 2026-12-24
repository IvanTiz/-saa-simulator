# CLAUDE.md — Simulatore AWS SAA-C03

Istruzioni per Claude Code su questo repository. Leggi anche `docs/SPEC.md` (cosa fa l'app) e `docs/QUESTION-GUIDE.md` (come si scrivono le domande).

## Cos'è
Simulatore d'esame per **AWS Certified Solutions Architect – Associate (SAA-C03)**, usato per lo studio personale e del team (esame previsto a fine dicembre 2026).
Oggi è una single-page app statica, senza build: `index.html` carica `styles.css`, il modulo ES `app.js` (che importa `diagrams.js`, `learn.js`, `labs.js` e `final.js`) e quattro file JSON (domande, argomenti, lezioni e glossario, guida d'esame); `study.js` e `study/q-NNNN.json` (spiegazioni di studio, spec 027) si caricano solo quando servono. Le flashcard (spec 021) sono state tolte il 12/12/2026 su richiesta dell'utente.

## Struttura
```
public/index.html    app: solo HTML (nessuna dipendenza, nessun build; divisione in spec 015)
public/styles.css    stile, a sezioni per schermata (base, home, esame, risultato, atlante)
public/app.js        logica dell'app (modulo ES): banca, esame, pratica, progressi, service worker, link "Segnala domanda" (spec 030)
public/diagrams.js   schemi SVG dell'atlante (oggetto `DG`, chiave = argomento), esporta `diag()`
public/final.js      composizione pura dell'Esame finale: composeFinal() → 65 domande da ripasso, punti deboli, mai viste, altre (spec 028)
public/schema.js     "La mia mappa": livello degli argomenti, testo della mappa aggiornamento del file .txt dell'utente e lettura dei suoi appunti (spec 039, 040, 041)
public/labs.js       9 laboratori interattivi: funzioni pure run(input) → {result, steps} + rendering nel pannello (spec 025)
public/credits.txt   crediti e licenza MIT del repository open SAA-C03 (copia pubblica di CREDITS.md, spec 025)
public/study.js      renderer della spiegazione di studio (modulo ES caricato al primo tocco; spec 027)
public/study/        spiegazioni di studio, un file q-NNNN.json per domanda, più index.json (spec 027) e schema.json (spec 039), generati da tools/study_check.py --index
public/diagrams/     diagrammi dei 148 pattern d'esame con icone AWS (p-NNN.png), generati da tools/pattern_diagrams.py (spec 027)
public/learn.js      lezioni Feynman, confronti, glossario ed export Markdown (modulo ES, solo rendering; spec 023)
public/learn.json    lezioni per argomento, 18 confronti, mini-lezioni per domanda, 110 schede del glossario, 27 FAQ, 148 pattern d'esame (spec 023, 025, 026, 027)
public/bank.json     banca domande (770; crescita a blocchi, spec 005 … 019, 024, 025, 026, 029, 034, 035, 036; opzioni lunghe spec 037, 038), formato in docs/SPEC.md
public/guide.json    exam guide SAA-C03 in inglese: 14 task statement, concetti con soglia, servizi in scope con stato (spec 026)
public/topics.json   22 argomenti: nome, pagine della dispensa, punti chiave, link alla doc AWS
public/sw.js         service worker (PWA, spec 008): network-first con timeout, uso offline
public/manifest.json, public/icons/   installazione come app (PWA)
tools/validate.py    validazione di bank.json, topics.json, learn.json e guide.json (va eseguito dopo ogni modifica ai dati)
tools/learn_check.py controlli di learn.json, usati da validate.py (spec 023)
tools/kinds.py       regole di tipo di ragionamento (kind) e qualificatore (qual) delle domande (spec 024)
tools/tasks.py       regole che propongono il task statement (task) di una domanda (spec 026)
tools/guide_check.py controlli di guide.json, del campo task e report di copertura della guida, usati da validate.py (spec 026)
tools/patterns.py    proposta dei pattern d'esame (pat) per le domande e copertura per argomento (spec 027)
tools/pattern_diagrams.py  diagrammi dei pattern con la libreria Python diagrams + Graphviz (spec 027); --check per la copertura
tools/classify.py    distribuzione di kind/qual; --propose per kind/qual, --tasks per il task delle domande nuove
tools/pdftext.py, tools/originality.py, tools/td_report.py   analisi locale del materiale di terzi (solo numeri) e controllo di originalità
tools/study_check.py controlli delle spiegazioni di studio, usati da validate.py; --index rigenera study/index.json e schema.json (spec 027, 039): va rifatto se cambi `main` o `tree`
tools/study_stamp.py impronta delle spiegazioni di studio, come lesson_stamp.py (spec 027)
tools/lesson_stamp.py impronta delle mini-lezioni: senza argomenti elenca quelle da rileggere, con gli id le marca come rilette
tools/compare_bank.py  confronto di bank.json con un ref git: id, risposte, dominio e argomento invariati
tools/check_refs.py  verifica online che gli URL in `refs` (domande e learn.json) siano pagine reali
tools/migrate_ids.py migrazione una tantum di bank.json da array a oggetti con id (già eseguita)
tests/smoke_test.py  test Playwright su viewport mobile, tema chiaro e scuro
tests/migration_test.py  test Playwright della migrazione di localStorage (indici → id)
tests/pwa_test.py    test Playwright di manifest, service worker e uso offline
tests/progress_test.py  test Playwright di esporta/importa progressi (file JSON)
tests/exam_test.py      test Playwright della modalità esame (revisione, ripresa dopo ricarica, consegna)
tests/sync_test.py      test Playwright della sincronizzazione con un gist GitHub (API simulata)
tests/study_expl_test.py test Playwright di classificazione, pattern, spiegazione di studio e id cancellati (spec 027)
tests/study_test.py     test Playwright di domande viste, ripasso spaziato e "Non sono sicuro" (spec 018)
tests/ready_test.py     test Playwright del pannello "Pronto all'esame?" (spec 020)
tests/path_test.py      test Playwright del percorso per domini: data di fine, tappe, spunte, verifica di dominio (spec 032)
tests/plan_test.py      test Playwright di percorso, tappe e fase finale (spec 032), checklist e obiettivo 85% (spec 025)
tests/timing_test.py    test Playwright del tempo per domanda e della modalità Sprint (spec 022)
tests/lesson_test.py    test Playwright delle mini-lezioni, del pannello dei collegamenti e dell'atlante (spec 023)
tests/glossary_test.py  test Playwright del glossario, delle FAQ, dell'export Markdown e della stampa (spec 023)
tests/types_test.py     test Playwright della pratica per tipo, dei tag tipo/qualificatore e delle Choose three (spec 024)
tests/labs_test.py      test Playwright dei laboratori nell'atlante e nel pannello (spec 025)
tests/labs_unit.mjs     test Node delle funzioni dei laboratori su tests/lab_cases.json (41 casi con fonte AWS)
tests/final_test.py     test Playwright dell'Esame finale: quote, ripresa, risultato per fonte, storico, evidenza (spec 028)
tests/final_unit.mjs    test Node di composeFinal(): 100 composizioni e casi limite (spec 028)
tests/notes_test.py     test Playwright delle domande e FAQ nate dagli appunti dell'utente (spec 029)
tests/report_test.py    test Playwright del link "Segnala un errore in questa domanda" (issue GitHub precompilata, spec 030)
tests/qual_test.py      test Playwright delle statistiche e della pratica per qualificatore (spec 031)
tests/long_test.py       test Playwright dell'esame e della pratica con testi lunghi (spec 037)
tests/review_test.py    test Playwright delle correzioni della review del 22/12/2026 (spec 033)
tests/flow_test.py      test Playwright del flusso di pratica, di "La mia mappa" e del file collegato (spec 039, 040); tests/mapask.py è il passo "Avanti" condiviso
tests/tasks_test.py     test Playwright della pratica per task e della sezione "Task della guida d'esame" (spec 026)
docs/                specifica, guida alle domande, prompt di avvio
docs/specs/          una spec per ogni sviluppo (NNN-nome.md)
specs/NNN-nome/      documenti spec-kit (spec, piano, data model, contratti, task) dalla spec 023
```

## Comandi
```bash
python3 -m http.server 8791 --directory public     # avvio locale → http://localhost:8791
python3 tools/validate.py                          # deve stampare OK, senza WARN
python3 tools/compare_bank.py main                 # se hai modificato domande esistenti
python3 tools/check_refs.py                        # se hai aggiunto o cambiato refs (serve la rete)
pip install playwright && python -m playwright install chromium   # una volta
python3 tests/smoke_test.py                        # con il server avviato
python3 tests/migration_test.py                    # con il server avviato
python3 tests/pwa_test.py                          # con il server avviato
python3 tests/progress_test.py                     # con il server avviato
python3 tests/exam_test.py                         # con il server avviato
python3 tests/sync_test.py                         # con il server avviato
python3 tests/study_test.py                        # con il server avviato
python3 tests/study_expl_test.py                   # con il server avviato
python3 tools/study_stamp.py                       # se hai modificato domande che hanno una spiegazione di studio
.venv/Scripts/python tools/pattern_diagrams.py p-NNN   # se aggiungi o cambi un pattern (serve Graphviz: winget install Graphviz.Graphviz)
python3 tests/ready_test.py                        # con il server avviato
python3 tests/path_test.py                         # con il server avviato
python3 tests/plan_test.py                         # con il server avviato
python3 tests/timing_test.py                       # con il server avviato
python3 tests/lesson_test.py                       # con il server avviato
python3 tests/glossary_test.py                     # con il server avviato
python3 tests/types_test.py                        # con il server avviato
python3 tests/tasks_test.py                        # con il server avviato
python3 tests/qual_test.py                         # con il server avviato
python3 tests/notes_test.py                        # con il server avviato
python3 tests/report_test.py                       # con il server avviato
python3 tests/review_test.py                       # con il server avviato
python3 tests/long_test.py                         # con il server avviato
python3 tests/flow_test.py                         # con il server avviato
python3 tests/labs_test.py                         # con il server avviato
node tests/labs_unit.mjs                           # casi di prova dei laboratori (Node)
python3 tests/final_test.py                        # con il server avviato
node tests/final_unit.mjs                          # composizione dell'Esame finale (Node)
python3 tools/originality.py "exam prep 11/exam prep 11"   # domande nuove vs materiale di terzi (solo in locale)
python3 tools/lesson_stamp.py                      # se hai modificato domande che hanno una mini-lezione
```
Su Windows Playwright è installato in `.venv` (escluso da git): usa `.venv/Scripts/python tests/...`.
Non aprire `index.html` con `file://`: il `fetch()` dei JSON fallisce. Usa sempre il server.

## Regole del progetto
- **Lingua:** interfaccia (pulsanti, menu, messaggi) in **italiano**; domande, opzioni, spiegazioni, nomi degli argomenti, punti di ripasso ed etichette degli schemi in **inglese**, con i termini ufficiali AWS. L'utente studia in inglese per ritrovare le stesse parole all'esame.
- **Lingua delle lezioni (eccezione, spec 023):** in `learn.json` le spiegazioni (mini-lezioni, lezioni per argomento, trappole, trucchi, FAQ) sono in **italiano**; keyword, qualificatori, regole d'esame, sintesi, tabelle di confronto e fatti del glossario restano in **inglese**. Domande e opzioni non si traducono mai nel quiz; l'unica traduzione italiana di domanda e opzioni sta nella spiegazione di studio (`tr`, spec 027).
- **Mini-lezioni:** le domande nuove (da `q-0627`) devono avere la loro mini-lezione, altrimenti `validate.py` dà errore. Se modifichi una domanda che ha una mini-lezione, rileggila e poi `python3 tools/lesson_stamp.py q-NNNN`. Gli id dei confronti (`k-NNN`), delle FAQ (`f-NNN`) e le chiavi del glossario non si cambiano e non si riusano. Regole di scrittura in `docs/QUESTION-GUIDE.md`.
- **Materiale di terzi protetto** (set di pratica commerciali come Tutorials Dojo, libri come la Official Study Guide, cartella `exam prep 11/` e PDF esclusi da git): solo **analisi** (numeri e nomi di concetti). Mai testo, scenari o opzioni nel repository; ogni domanda nuova supera `tools/originality.py`.
- **Spiegazioni di studio e pattern (spec 027):** ogni domanda può avere `public/study/q-NNNN.json`, scritto a mano in italiano sul modello dell'esempio dell'utente, **senza flashcard**; le opzioni si citano solo con segnaposto `{i}` (indice originale), mai con lettere. Dal 13/12/2026 tutte le domande l'hanno (770 al 23/12/2026), ed è **obbligatoria** per ogni domanda (anche le nuove): se manca, `validate.py` dà errore. Se modifichi una domanda che ha una spiegazione, rileggila e poi `python3 tools/study_stamp.py q-NNNN`. Il campo `pat` di una domanda (1–2 id `p-NNN`) collega il pattern d'esame: proposte con `tools/patterns.py --propose`, riviste a mano; obiettivo ≥ 80% delle domande. Il pilastro non è un campo: si ricava dal dominio.
- **Diagrammi dei pattern (spec 027):** ogni pattern di `learn.json` ha `public/diagrams/<id>.png`, disegnato a mano in `tools/pattern_diagrams.py` (nodi, gruppi, frecce) con le AWS Architecture Icons della libreria `diagrams`; `validate.py` dà errore se manca. Un pattern nuovo richiede la sua voce `P(...)` nello script e il PNG rigenerato. Formato verticale per il telefono, etichette in inglese, massimo 200 KB. Le icone si usano solo per diagrammi di architettura (crediti in `CREDITS.md`).
- **Tipo e qualificatore:** ogni domanda ha `kind` (service, qualifier, config, troubleshoot, migration, concept) e `qual` (cost, overhead, secure, available, performance, fastest, none), coerenti con il testo (regole in `tools/kinds.py`, controllate da `validate.py`). Risposte multiple: 2 risposte = "(Choose two.)" e 5 opzioni, 3 risposte = "(Choose three.)" e 6 opzioni.
- **Servizi fuori scope (spec 027):** `guide.json` → `outscope` è la copia dell'elenco inglese dei servizi fuori scope della guida SAA-C03 (con URL e data di lettura). Un servizio fuori scope (per esempio AWS CDK, Cloud Map, Fault Injection Service, Personalize, Lightsail, CodeDeploy) non compare mai in una domanda: `validate.py` dà ERROR se è nella risposta giusta e WARN se è in un distrattore o nel testo. Il pattern IaC usa CloudFormation, non CDK.
- **Solo servizi d'esame (spec 033, richiesta dell'utente del 22/12/2026):** il materiale riguarda i servizi della guida SAA-C03. Un servizio che non sta nell'elenco in scope non diventa la risposta giusta di una domanda nuova né un argomento delle lezioni; gli id tolti per questo motivo stanno in `DELETED_IDS` (`tools/validate.py`).
- **Task statement e guida d'esame (spec 026):** ogni domanda ha `task` (es. "2.2", stesso dominio), proposto con `tools/classify.py --tasks` e rivisto. La fonte è **sempre la versione inglese** della exam guide (mai `/it_it/`, le liste non sono allineate); `public/guide.json` ne è la copia di lavoro con la data di lettura. `validate.py` avvisa se un task ha meno di 15 domande, un concetto della guida meno del suo minimo o un servizio in scope attivo nessuna risposta giusta.
- **Contenuti open (MIT, spec 025):** dal repository `ChathurangaVKD/AWS-Certified-Solutions-Architect-Associate-SAA-C03` (commit `85e7e15`) si prende solo ciò che manca, **riscritto e riverificato** sulla doc AWS; ogni elemento derivato porta `origin: "mit-saa-c03"` (domande, pattern) o la riga di provenienza (laboratori, schemi) con link a `credits.txt`. L'avviso MIT sta in `CREDITS.md` e `public/credits.txt`. Gli id `q-0901`–`q-0924` sono il blocco della spec 025.
- **Laboratori:** le regole stanno in funzioni pure di `labs.js`; ogni modifica va coperta da un caso in `tests/lab_cases.json` con la sua fonte (`check_refs.py` controlla anche quelle); prezzi e sconti sono parametri modificabili, mai verità fisse.
- **Fonti:** ogni fatto (limiti, valori, comportamento dei servizi) va verificato sulla documentazione ufficiale AWS (docs.aws.amazon.com, aws.amazon.com). Mai inventare servizi, funzionalità o opzioni.
- **Regola dei 3 mesi:** le FAQ di AWS Certification dicono che una novità entra negli esami solo dopo 3 mesi di disponibilità generale. La risposta corretta usa i valori in vigore da almeno 3 mesi prima della data d'esame; le novità più recenti vanno solo nella spiegazione, come nota (esempio: timeout Lambda di 30 minuti dal 19/11/2026 → la risposta d'esame resta 15 minuti).
- **Servizi dismessi o chiusi ai nuovi clienti** (OpsWorks, QLDB, Data Pipeline, Snowball Edge, App Runner, Spot blocks, Proton…; elenco `RETIRED` in `tools/validate.py`): mai come risposta corretta; ammessi come distrattori solo se ancora plausibili.
- **Dispensa del corso** (Architecting on AWS 7.12.9): è materiale protetto da copyright, non va mai copiata nel repository. Si citano solo modulo e pagine (`"m"` in topics.json).
- **Mobile first:** l'utente studia dal telefono (app Claude). Ogni modifica alla UI va provata con `tests/smoke_test.py` (tocco, temi chiaro e scuro). Target touch ≥ 44 px, nessuno scroll orizzontale a 360 px.
- **Colori:** le variabili CSS usano `light-dark()` con un blocco `@supports not` di fallback per i browser più vecchi (iOS non aggiornati). Non rimuovere il fallback: senza, la selezione delle risposte diventa invisibile.
- **Dati utente:** storico, errori e statistiche per argomento stanno in `localStorage` (chiavi `saa_hist`, `saa_wrong`, `saa_topic`, `saa_ver`, `saa_q`, `saa_date`, `saa_check`, `saa_path`, `saa_note` (mappa di ripasso, spec 040, 041); `saa_impno` = blocchi di appunti scartati, solo locale; `saa_exam` e `saa_prac` sono le sessioni in corso, solo locali; `saa_cards` delle vecchie flashcard viene cancellata all'avvio e ignorata negli import), sempre dentro try/catch. Si spostano tra dispositivi con Esporta/Importa progressi (spec 009) o con la sincronizzazione su un gist GitHub segreto (spec 016, chiave `saa_sync` con il token: mai in `PDEF`, mai esportata): se aggiungi o cambi una chiave, aggiorna `PDEF` e `parseProg()` in `app.js` e, se cambia la struttura, il campo `format` del file. Gli errori sono salvati come **`id`** delle domande. Regola: un `id` non si cambia e non si riusa mai, nemmeno dopo aver cancellato la domanda; le domande nuove prendono il prossimo id libero (lo stampa `validate.py`). Riordinare la banca è sicuro. Nel codice una domanda si identifica sempre per `id` (`BY_ID`, `Q(it)`), mai per posizione.

- **PWA (service worker):** le modifiche a domande e app arrivano da sole agli utenti, perché `sw.js` usa network-first; non serve cambiare versione. Cambia `VERSION` in `sw.js` solo se cambi la logica del service worker. Un file nuovo che deve funzionare offline va aggiunto a `SHELL` in `sw.js` (e cambiato `VERSION`, come per `styles.css`, `app.js` e `diagrams.js` nella spec 015).

## Prima di consegnare una modifica
1. `python3 tools/validate.py` → OK, senza WARN (le regole di lunghezza R1–R4 sono in `docs/QUESTION-GUIDE.md`). Se hai toccato domande esistenti: `compare_bank.py main` → OK; se hai toccato `refs`: `check_refs.py` → OK.
2. `python3 tests/smoke_test.py`, `python3 tests/migration_test.py`, `python3 tests/pwa_test.py`, `python3 tests/progress_test.py`, `python3 tests/exam_test.py`, `python3 tests/sync_test.py`, `python3 tests/study_test.py`, `python3 tests/study_expl_test.py`, `python3 tests/ready_test.py`, `python3 tests/path_test.py`, `python3 tests/plan_test.py`, `python3 tests/timing_test.py`, `python3 tests/lesson_test.py`, `python3 tests/glossary_test.py`, `python3 tests/types_test.py`, `python3 tests/tasks_test.py`, `python3 tests/qual_test.py`, `python3 tests/notes_test.py`, `python3 tests/report_test.py`, `python3 tests/review_test.py`, `python3 tests/long_test.py`, `python3 tests/flow_test.py`, `python3 tests/labs_test.py`, `python3 tests/final_test.py`, `node tests/labs_unit.mjs` e `node tests/final_unit.mjs` → OK; `python3 tools/lesson_stamp.py` e `python3 tools/study_stamp.py` → nessuna mini-lezione o spiegazione da rileggere.
3. Prova a mano: un esame completo (65 domande, timer, consegna) e il ripasso di un argomento.
