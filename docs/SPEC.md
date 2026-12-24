# Specifica — Simulatore AWS SAA-C03

## 1. Obiettivo
Allenarsi all'esame SAA-C03 con domande nello stile ufficiale, capire subito perché una risposta è giusta o sbagliata e ripassare sugli argomenti deboli, con riferimenti alla dispensa del corso e alla documentazione AWS.

## 2. Formato dell'esame da riprodurre
| Voce | Valore |
|---|---|
| Domande | 65 (all'esame reale 50 valutate + 15 non valutate, indistinguibili) |
| Tempo | 130 minuti |
| Punteggio | scala 100–1000, soglia 720 |
| Tipi | multiple choice (1 su 4), multiple response ("Choose two", 2 su 5) |
| Pesi dei domini | 1 Secure 30% · 2 Resilient 26% · 3 High-Performing 24% · 4 Cost-Optimized 20% |

Composizione di ogni esame simulato: 20 / 17 / 15 / 13 domande, estratte a caso per dominio, con l'ordine delle opzioni mescolato.

## 3. Funzioni attuali (v1, in produzione come artifact)
**Home**
- **Pronto all'esame?** (spec 020): data dell'esame e conto alla rovescia, obiettivi di preparazione con verdetto; dalla spec 032 il percorso per domini al posto del piano del giorno.
- Riquadro con i numeri dell'esame e la dimensione della banca.
- **Esame completo:** 65 domande (prima quelle mai viste, spec 018), timer (rosso sotto i 10 minuti, consegna automatica a 0), domande da segnare, navigatore a griglia, consegna con conferma.
- **Pratica mirata:** filtri per dominio, argomento e numero di domande (10/20/30/tutte); dopo ogni risposta "Verifica" mostra esito, spiegazione, i link "Fonte" alla documentazione AWS della domanda (spec 004; anche nella revisione dell'esame e nel ripasso), argomento, pagine della dispensa e il riquadro "Diagram and review notes".
- **Sprint** (spec 022): 10 domande in 20 minuti con le regole dell'esame, per allenare il ritmo.
- **Esame finale** (spec 028): 65 domande in 130 minuti con le quote dei domini, scelte per dominio da quattro fonti: ripasso (errori e "Non sono sicuro", fino al 40%), punti deboli (argomenti o task con almeno 10 risposte e meno del 70%, fino al 30%), mai viste, altre (le meno viste); mescolate. Risultato con le giuste per fonte; nello storico "Finale", che conta come esame nel pannello "Pronto all'esame?". Nella settimana dell'esame (0–7 giorni) il pulsante è in evidenza e il piano lo propone al posto dell'esame completo.
- **Piano del giorno e scheda Domini** (spec 028, 16/12/2026): il piano propone sempre un esame e non propone argomenti; la scheda "Domini" del pannello "Pronto all'esame?" spunta da sola i domini superati (≥ 80% delle domande viste e ≥ 75% di giuste) e avvia la pratica sul dominio toccato.
- **Percorso per domini** (spec 032, 19/12/2026): sostituisce piano del giorno e scheda Domini. L'utente sceglie la data di fine percorso (`saa_path`); 4 tappe in ordine 1 → 4, ognuna con la sua data di fine in proporzione alle domande del dominio e i passi: slide (modulo e pagine della dispensa) e lezione per argomento, pattern d'esame del dominio (spunte manuali), laboratori facoltativi, domande (80% viste, 75% giuste), errori del dominio (al massimo 5), verifica di 30 domande in 60 minuti (≥ 75%). Stato «In linea» o «In ritardo di N giorni», pulsante Continua; poi la fase finale (obiettivi, esami, checklist). → `specs/032-domain-path/spec.md`
- **Flashcard** (spec 021): tolte il 12/12/2026 su richiesta dell'utente (non le usava); i file di progressi con `saa_cards` si importano ancora e il campo viene ignorato.
- **Laboratori** (spec 025): 9 calcolatori nell'atlante e nelle schede degli argomenti (valutazione IAM, SG/NACL, CIDR, strategia DR, allarme M su N, mix d'acquisto EC2, rete o trasferimento fisico, costo Athena, shard Kinesis), con passaggi numerati, regola d'esame, fonti e provenienza; nel piano del giorno.
- **Pattern d'esame** (spec 025): 49 coppie requisito → architettura con servizi, trappola e fonti, quarta sotto-scheda del glossario e sezione dell'export Markdown.
- **Metodo di studio** (spec 025): percorso dai giorni rimasti, piano del giorno in mattina/pomeriggio/sera, checklist pre-esame (`saa_check`), obiettivo 85% nelle ultime 3 simulazioni; crediti MIT in `credits.txt`.
- **Ripassa errori:** domande sbagliate e quelle giuste ma "non sicure"; una domanda esce dopo 2 risposte giuste e sicure in giorni diversi (spec 018).
- **Copertura della banca:** domande viste e percentuale di giuste al primo tentativo (spec 018).
- **Argomenti da ripassare:** i 5 argomenti con la percentuale più bassa (minimo 3 risposte).
- **Storico:** ultimi tentativi con data, modalità, corrette e punteggio stimato.

**Domanda**
- Tocco su un'opzione = selezione evidente (bordo, cerchio pieno, ✓) più il messaggio "Risposta registrata: X ✓" o "Selezionate n/2".
- Tastiera: A–E per rispondere, frecce per navigare.

**Risultati**
- Punteggio stimato `round(100 + 900 × % corrette)`: è una stima lineare, non la scala reale di AWS.
- Barre per dominio (rosse sotto il 70%), argomenti da ripassare di quel tentativo, revisione filtrabile (sbagliate / segnate / più lente / tutte) con le spiegazioni.
- Tempo (spec 022): media a domanda rispetto ai 2:00 dell'esame, le 5 domande più lente, tag ⏱ su ogni domanda.

**Lezioni Feynman e glossario** (spec 023, file `learn.json`)
- **Mini-lezione** dopo "Verifica" (pratica, ripassa errori) e nella revisione di esame e Sprint dopo la consegna: in parole semplici, keyword, cosa chiede davvero, perché la giusta, perché non le altre (una riga per opzione sbagliata, con la lettera mostrata), regola d'esame, collegamenti (argomento, confronti, glossario) che si aprono in un pannello sopra la domanda. Spiegazione in italiano, keyword e regole in inglese. Le domande senza mini-lezione mostrano la spiegazione di sempre (blocco 1: 122 su 626).
- **Glossario** (scheda fissa, nascosta solo durante esame e Sprint in corso): 78 schede servizio con lo stesso schema (tipo, sintesi "X → Y", cosa ha, cosa non ha, funzionalità, correlazioni, trucchi, mapping requisito → servizio → funzionalità, note, fonti), vista "Sintesi da memorizzare", 27 FAQ di ragionamento, ricerca e filtri, esportazione Markdown e stampa/PDF.
- **Confronti**: 18 tabelle di servizi confondibili, dall'atlante e dalle lezioni.

**Task della guida d'esame** (spec 026): ogni domanda ha il task statement della guida ufficiale (1.1–4.4); filtro "Task della guida" in Pratica mirata (il dominio segue il task); sezione "Task della guida d'esame" in home con percentuale e domande viste per task e "Pratica su questo task" sul più debole (≥ 10 risposte, sotto il 70%); nel piano del giorno la pratica mirata sul task più debole. Tutto calcolato da `saa_q`, nessun dato utente nuovo.

**Spiegazione di studio, classificazione e pattern** (spec 027)
- Dopo "Verifica" e nella revisione: riga di classificazione (dominio, pilastro ricavato dal dominio, task) e chip "Pattern: …" che aprono il pattern d'esame con il suo diagramma (148 pattern, PNG con icone AWS in `public/diagrams/`).
- Pulsante **📖 Spiegazione di studio** (tutte le 770 domande): intestazione, confronto con la risposta data, traduzione tecnica in italiano, perché la giusta (requisiti → soluzione, schema, esempio), analisi guidata (keyword, attributi, verbi, concetti impliciti, passi, tabella opzioni × requisiti, ogni distrattore e approfondimento, tabella comparativa), rule of thumb con albero, trappole, fonti AWS, sintesi. Niente flashcard. Il file si carica solo al primo tocco; offline funziona dopo una prima apertura.
- Link **⚑ Segnala un errore in questa domanda** sotto ogni spiegazione (pratica e revisione): apre in una nuova scheda una issue GitHub del repository con titolo `[q-NNNN] Segnalazione domanda`, etichetta `bug`, id, dominio, argomento, task, inizio del testo e risposta giusta; nessun dato personale (spec 030).
- Fuori scope: nessuna domanda ha come risposta un servizio dell'elenco fuori scope della guida inglese (`guide.json` → `outscope`).

**Tipi di domanda** (spec 024): filtro "Tipo di domanda" in Pratica mirata; tipo e qualificatore mostrati dopo la verifica e nella revisione (mai durante esame/Sprint); sezione "Tipi di domanda" in home con le percentuali per tipo e "Pratica su questo tipo"; domande "Choose three".

**Qualificatori** (spec 031): filtro "Qualificatore" in Pratica mirata; sezione "Qualificatori" in home con la percentuale di risposte giuste per qualificatore (MOST cost-effective, LEAST operational overhead, MOST secure, Highly available, Best performance, Fastest / least effort), dal più debole, solo con almeno 5 risposte, e "Pratica su questo qualificatore" sotto il 70%. I dati vengono da `saa_q`: nessuna chiave nuova.

**Ripasso**
- Scheda "Tips & tricks d'esame" (spec 017): metodo dei tre giri, lettura delle domande, tabella keyword → answer.
- 22 schede (una per argomento), ognuna con la **lezione Feynman** (idea, paragone, come leggere lo schema, regole d'esame, trappole, da memorizzare) e la copertura delle mini-lezioni: diagramma SVG (17 argomenti ne hanno uno; s3, ddb, iam ed ec2 ne hanno due), punti chiave in inglese, pagine della dispensa, link alla doc AWS, pulsante "Pratica su questo argomento".

## 4. Modello dati
### bank.json
Array di oggetti, uno per domanda (dettagli e motivazioni in `docs/specs/001-stable-ids.md`):
```json
{ "id": "q-0001", "domain": 2, "topic": "msg", "question": "An order service calls …?",
  "options": ["opt A", "opt B", "opt C", "opt D"], "answers": [0],
  "explanation": "Explanation …", "refs": ["https://docs.aws.amazon.com/…"], "updated": "2026-12-04" }
```
| Campo | Note |
|---|---|
| id | `q-NNNN`, unico, **non si cambia e non si riusa** (anche dopo una cancellazione); il prossimo libero lo stampa `validate.py` |
| domain | 1–4 |
| topic | chiave in topics.json |
| question | inglese; le multi-answer finiscono con "(Choose two.)" |
| options | 4 (single), 5 (Choose two) o 6 (Choose three) |
| answers | indici (in `options`) delle risposte corrette: 1, 2 o 3 |
| kind | tipo di ragionamento: service, qualifier, config, troubleshoot, migration, concept (spec 024) |
| qual | qualificatore: cost, overhead, secure, available, performance, fastest, none (spec 024) |
| task | task statement della guida d'esame, es. `"2.2"`, dello stesso dominio della domanda; elenco in `guide.json` (spec 026) |
| explanation | inglese; perché la giusta è giusta e le altre no |
| refs | obbligatorio (spec 003); almeno un URL `https` su docs.aws.amazon.com o aws.amazon.com che conferma la risposta |
| updated | data ISO dell'ultima modifica sostanziale |

### topics.json
```json
"vpc": { "n": "VPC: subnets, internet gateway, NAT", "m": "Module 3 · pp. 118-134",
         "p": ["key point", "…"], "l": [["Doc title", "https://docs.aws.amazon.com/…"]] }
```
Argomenti: wa, infra, iam, vpc, sgnacl, conn, ec2, ebs, s3, files, db, ddb, mon, elb, iac, cont, msg, edge, sec, dr, cost, data.
I diagrammi sono funzioni JS in `diagrams.js` (oggetto `DG`, chiave = argomento).

### guide.json (spec 026)
Catalogo della guida d'esame **inglese**: `source`, `inscope`, `read` (data di lettura), `tasks` (14, con dominio e titolo ufficiale), `concepts` (concetti dei task con regex e minimo di domande), `services` (lista in scope con `status` `active` o `exception` + `why`). `validate.py` lo usa per i controlli sul campo `task` e per il report di copertura; l'app solo per i titoli dei task.

### learn.json (spec 023)
File opzionale `{format: 1, topics, compare, questions, glossary, faq}`: lezioni per argomento, confronti (`k-NNN`), mini-lezioni per id di domanda (con l'impronta `h` della domanda), schede del glossario (chiave slug), FAQ (`f-NNN`). Id e chiavi non si cambiano e non si riusano. Formato e regole: `specs/023-feynman-lessons/data-model.md` e `contracts/learn-json.md`; controlli in `tools/learn_check.py` (chiamato da `validate.py`). Nessun dato utente nuovo.

### study/q-NNNN.json (spec 027)
Una spiegazione di studio per domanda (obbligatoria per tutte), più `study/index.json` con l'elenco degli id (`python3 tools/study_check.py --index`). Campi: `id`, `h` (impronta della domanda), `updated`, `diff`, `main`, `topics`, `tr` (traduzione di domanda e opzioni), `ok`, `an`, `rules`, `tree`, `traps`, `refs`, `sum`. Le opzioni si citano con `{i}` (indice originale), perché l'app mescola l'ordine. Controlli in `tools/study_check.py`; regole di scrittura in `docs/QUESTION-GUIDE.md`. Nel bank.json il campo opzionale `pat` (1–2 id `p-NNN`) collega i pattern d'esame di `learn.json`.

### localStorage
| Chiave | Contenuto |
|---|---|
| `saa_hist` | ultimi 30 tentativi `{t, m, c, n, s}` |
| `saa_wrong` | `id` delle domande sbagliate (gli id non più presenti nella banca vengono ignorati) |
| `saa_ver` | versione del formato dei dati locali; `2` = `saa_wrong` con id. Senza, all'avvio gli indici della v1 vengono convertiti in id |
| `saa_topic` | `{topic: {c, n}}` corrette / risposte per argomento |
| `saa_date` | data dell'esame `YYYY-MM-DD`, `""` se non impostata (spec 020) |
| `saa_cards` | rimossa con le flashcard (12/12/2026): cancellata all'avvio, ignorata negli import |
| `saa_q` | `{id: {n, c, f, r, d}}` stato per domanda: risposte, giuste, prima giusta, passi di ripasso, giorno (spec 018) |
| `saa_exam` | esame, Sprint o esame finale in corso (non esportato): `{v, end, cur, k, dur, items: [{id, o, sel, f, ms, s}]}`; `k` = `exam`, `sprint` o `final`, `s` = fonte della domanda nell'esame finale (`r`, `w`, `u`, `o`; spec 028) |

Le sette chiavi si esportano e importano come file JSON (`{app, format, exported, data}`), vedi `docs/specs/009-progress-export.md`. L'import sostituisce i dati, non li fonde.

## 5. Problemi noti
1. ~~La risposta corretta era spesso la più lunga (in 169 domande su 260; 75 casi estremi): la lunghezza tradiva la risposta.~~ Risolto con la spec 002: zero WARN di lunghezza, giusta più lunga nel 21% delle domande, regole R1–R4 in `validate.py`.
2. ~~Gli errori e le statistiche sono legati agli **indici** di bank.json, non a ID stabili.~~ Risolto con la spec 001 (ID stabili).
3. I dati restano in un solo browser: niente sincronizzazione tra telefono e PC, niente statistiche di team.
4. Il punteggio è una stima lineare.
5. Distribuzione tra argomenti non uniforme. Con il blocco 1 della spec 005 ogni argomento ha almeno 10 domande; dopo il blocco 3 (350 domande) per dominio siamo al 30/26/24/20%, uguale ai pesi d'esame.

6. ~~Testi delle domande molto più corti dell'esame (media 26 parole).~~ Risolto con la spec 006: media 56 parole, tutte ≥ 50.

## 6. Backlog proposto (in ordine)
**Fase 1 — qualità dei contenuti**
- [x] Riequilibrare la lunghezza delle opzioni (accorciare la giusta, allungare i distrattori), senza cambiare il significato. → `docs/specs/002-option-balance.md`
- [x] Passare a ID stabili: ogni domanda diventa un oggetto `{id, domain, topic, question, options, answers, explanation, refs?, updated}`; migrare `saa_wrong` dagli indici agli ID. → `docs/specs/001-stable-ids.md`
- [x] Aggiungere `refs` (URL della doc AWS) per singola domanda, non solo per argomento. → `docs/specs/003-question-refs.md`
- [x] Mostrare i `refs` della domanda nell'app (link "Fonte" sotto la spiegazione). → `docs/specs/004-source-links.md`
- [x] Portare ogni argomento ad almeno 10 domande e arrivare a 350–400 domande (350, blocchi 1–3). → `docs/specs/005-bank-growth.md`
- [x] Coprire ogni concetto della exam guide (528 domande, blocchi 1–5). → `docs/specs/010-exam-guide-coverage.md`
- [x] Rileggere tutta la banca (528 domande): nessuna risposta errata, 6 domande sostituite o corrette, 41 scenari riscritti. → `docs/specs/011-bank-review.md`
- [x] Rinforzo sui 14 argomenti scelti dall'utente (25 domande, 553 in totale). → `docs/specs/013-weak-topics.md`
- [x] Quiz di 20 domande dell'utente adattato alle regole della banca; il suo stile diventa il modello per formulazione e opzioni (573 in totale). → `docs/specs/014-user-quiz.md`
- [x] Tips & tricks dal materiale d'esame dell'utente: 13 domande, punti chiave, 5 schemi nuovi e scheda di strategia (586 in totale). → `docs/specs/017-exam-tips.md`
- [x] 40 domande "Choose two": le risposte multiple passano da 17 a 57 (9%), 626 in totale. → `docs/specs/019-multi-response.md`

**Fase 2 — app**
- [x] Lezioni Feynman, confronti e glossario con FAQ (blocco 1: 22 lezioni, 18 confronti, 122 mini-lezioni, 78 schede, 23 FAQ). → `docs/specs/023-feynman-lessons.md`
- [x] Mini-lezioni per tutte le domande (770/770 al 23/12/2026).
- [x] Integrazione del repository open SAA-C03 (MIT): metodo di studio, 19 domande, 9 laboratori, 6 schemi, 49 pattern, crediti. → `docs/specs/025-mit-repo-import.md`
- [x] Copertura della exam guide ufficiale (versione inglese): task statement su ogni domanda, report di copertura, 40 domande sui concetti e servizi scoperti, pratica e prontezza per task, 20 schede e 20 flashcard (764 domande). → `specs/026-exam-guide-coverage/`
- [x] Spiegazione di studio completa per tutte le 764 domande, classificazione (dominio, pilastro, task), 149 pattern con diagrammi AWS e pulizia dei servizi fuori scope. → `specs/027-study-explanations/`
- [x] Tipi di domanda, qualificatori, Choose three e 79 domande sulle lacune emerse dall'analisi dei set di pratica (705 domande). → `docs/specs/024-question-types-gaps.md`
- [x] Separare il codice: `index.html`, `styles.css`, `app.js`, `diagrams.js`, senza build (moduli ES). → `docs/specs/015-split-code.md`
- [x] PWA (manifest + service worker) per usarla offline in metro. → `docs/specs/008-pwa.md`
- [x] Esporta/importa i progressi in JSON (per passare da telefono a PC). → `docs/specs/009-progress-export.md`
- [x] Statistiche per qualificatore (MOST cost-effective, LEAST operational overhead…) con filtro e pratica sul più debole. → `specs/031-qualifier-stats/`
- [x] Segnala domanda: link sotto la spiegazione che apre una issue GitHub precompilata (id, testo, risposta giusta; nessun dato personale). → `specs/030-report-question/`
- [x] Lacune dagli appunti personali: 6 domande (ACM, CloudFront dinamico, scaling su SQS, EFS da VPC in peering, read replica, default dei security group) e 4 FAQ che correggono gli errori degli appunti (770 domande). → `specs/029-notes-gaps/`
- [x] Review di codice e contenuti: 8 correzioni nell'app, 7 domande corrette, 20 tolte perché la risposta era un servizio non citato dalla guida (750 domande). → `docs/specs/033-review-fixes.md`
- [x] Review di conformità con gli esempi ufficiali AWS: 10 domande sui concetti mancanti e 2 correzioni (760 domande). → `docs/specs/034-exam-gap-questions.md`
- [x] Lacune emerse dai set di pratica: 9 domande originali e opzioni più realistiche in 6 domande (769 domande). → `docs/specs/035-practice-gap-questions.md`
- [x] Opzioni in forma d'esame (azioni complete e parallele) in 181 domande e `q-0996` (770 domande). → `docs/specs/036-realistic-options.md`
- [x] Esame e pratica con testi lunghi come all'esame: 65 domande con opzioni in più passaggi, domanda finale in un paragrafo a sé. → `docs/specs/037-exam-length-texts.md`
- [x] Opzioni lunghe come all'esame in tutta la pratica: 668 domande riscritte, 753 su 770 in formato lungo; font non bloccanti. → `docs/specs/038-long-practice.md`
- [x] Flusso di pratica (argomento nascosto, un pulsante, ripresa, errori a gruppi di 20) e "Il mio schema" dagli errori, con file .txt collegato. → `docs/specs/039-study-flow.md`
- [x] "La mia mappa": mappa concettuale degli argomenti deboli al posto dello schema, con conferma prima di ogni inserimento. → `docs/specs/040-concept-map.md`
- [x] "Importa i miei appunti": i blocchi del file dell'utente nella mappa, con un Sì per ognuno. → `docs/specs/041-import-notes.md`
- [x] Esame della settimana finale: 65 domande a tempo da ripasso, punti deboli e mai viste, risultato per fonte. → `specs/028-final-week-exam/`, `docs/specs/028-final-week-exam.md`
- [x] Tempo per domanda (media, più lente, filtro) e modalità Sprint. → `docs/specs/022-question-timing.md`
- [x] ~~Flashcard requisito → servizio~~ (spec 021), poi tolte su richiesta dell'utente (12/12/2026).
- [x] Pannello "Pronto all'esame?": data, obiettivi, piano del giorno. → `docs/specs/020-readiness.md`
- [x] Domande viste, ripasso spaziato e "Non sono sicuro". → `docs/specs/018-study-tracking.md`
- [x] Modalità "esame reale": nessun indizio su dominio e argomento, pagina di revisione prima della consegna, ripresa dopo una chiusura. → `docs/specs/012-exam-mode.md`

**Fase 3 — team (opzionale)**
- [x] Sincronizzare i progressi tra dispositivi: gist GitHub segreto letto e scritto dal browser, senza server (l'utente non ha un account AWS). → `docs/specs/016-gist-sync.md`
- [ ] Statistiche del team: rimandate, servirebbe un backend.
- [x] Login: non serve Cognito, l'accesso al gist usa un token GitHub personale (spec 016).

## 7. Criteri di accettazione generali
- `tools/validate.py` → OK; `tests/smoke_test.py`, `tests/migration_test.py`, `tests/pwa_test.py`, `tests/progress_test.py`, `tests/exam_test.py`, `tests/study_test.py`, `tests/ready_test.py`, `tests/plan_test.py`, `tests/timing_test.py`, `tests/lesson_test.py`, `tests/glossary_test.py`, `tests/types_test.py`, `tests/tasks_test.py`, `tests/qual_test.py` e `tests/final_test.py` → OK, `node tests/final_unit.mjs` → OK; `tools/lesson_stamp.py` senza mini-lezioni da rileggere.
- Nessuno scroll orizzontale a 360 px; target ≥ 44 px; contrasto leggibile in entrambi i temi.
- Nessun fatto nuovo senza una fonte ufficiale AWS; regola dei 3 mesi rispettata.
