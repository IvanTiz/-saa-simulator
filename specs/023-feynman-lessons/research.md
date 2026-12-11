# Research — Spec 023 Lezioni Feynman

Nessun `NEEDS CLARIFICATION` nel Technical Context: lo scope è stato chiarito con l'utente nella spec. Qui le decisioni tecniche.

## R1. Dove stanno i dati delle lezioni

- **Decision**: un nuovo file `public/learn.json` con tre sezioni: `topics` (lezioni di argomento, chiave = argomento), `compare` (confronti, chiave = `k-NNN`), `questions` (mini-lezioni, chiave = id domanda `q-NNNN`).
- **Rationale**: le mini-lezioni sono contenuto *diverso* dalla domanda (italiano, scritto a blocchi) e opzionale: tenerle fuori da `bank.json` lascia invariati `compare_bank.py`, le regole R1–R4 e il formato della banca; un file opzionale si gestisce come `cards.json` (se manca, l'app funziona). Un solo file = una sola voce in `SHELL` e un solo caricamento.
- **Alternatives considered**: campo `lesson` dentro ogni domanda di `bank.json` (scartato: la banca diventa ~2,5× più grande e ogni ritocco di una lezione sembra una modifica della domanda); lezioni di argomento dentro `topics.json` (scartato: topics.json ha chiavi brevi e serve all'avvio; meglio tutto il materiale didattico in un posto); un file per argomento (scartato: 22 voci in SHELL, più fetch).

## R2. Come si riferiscono i distrattori alle opzioni

- **Decision**: `no` è un oggetto `{ "<indice in options>": "testo" }`, con gli stessi indici di `answers` (posizione nell'array `options` della banca, non la lettera mostrata).
- **Rationale**: le opzioni vengono mescolate (`it.o`); l'indice originale è stabile come per `answers`. L'app mostra ogni riga con la lettera corrente (`L[it.o.indexOf(k)]`) e l'inizio del testo dell'opzione, così l'utente riconosce l'opzione anche nella revisione (FR-017).
- **Alternatives considered**: lettere A–D (sbagliate dopo il mescolamento); copia del testo dell'opzione (duplicato, si rompe al primo ritocco).

## R3. Scoprire mini-lezioni superate (domanda modificata)

- **Decision**: ogni mini-lezione ha `h` = primi 8 caratteri esadecimali di SHA-1 di `question + "\n" + options.join("\n") + "\n" + answers`. `validate.py` dà **ERROR** se `h` non coincide; `tools/lesson_stamp.py q-0001 …` ricalcola `h` dopo che la mini-lezione è stata riletta.
- **Rationale**: una modifica alla domanda rende possibile che la lezione descriva opzioni che non esistono più (edge case della spec). L'errore obbliga a rileggerla; lo strumento evita di calcolare hash a mano. Errore e non avviso perché il contenuto sarebbe sbagliato davanti all'utente.
- **Alternatives considered**: confronto della data `updated` (non coglie i ritocchi senza cambio data); nessun controllo (rischio di spiegazioni sbagliate).

## R4. Collegamenti: pannello sovrapposto invece di cambiare schermata

- **Decision**: i collegamenti "Argomento", "Confronta" e "Flashcard" della mini-lezione aprono un pannello sovrapposto (div a tutto schermo, `role="dialog"`, `aria-modal`, pulsante "Chiudi" 44 px, Esc) con il contenuto richiesto: scheda argomento (schema + lezione), tabella di confronto, flashcard (fronte e retro, senza pulsanti "Lo sapevo": non tocca `saa_cards`). Le fonti AWS restano link esterni.
- **Rationale**: FR-018 e SC-003 (apri con un tocco, torna con un tocco, sessione intatta) si ottengono senza toccare `show()`, il timer o lo stato dell'esame/pratica; il tempo per domanda non conta già dopo "Verifica" (spec 022). Un div invece di `<dialog>` evita differenze su iOS vecchi, coerente con il fallback colori.
- **Alternatives considered**: navigare all'atlante e ritornare (serve salvare/ripristinare la posizione, rischio con l'esame in revisione); link in nuova scheda (rompe la PWA installata).

## R5. Caricamento di learn.json

- **Decision**: `fetch("learn.json")` parte insieme agli altri ma **non** è dentro il `Promise.all` che abilita la home: quando arriva si salva in `LN` e si ridisegna l'atlante. Validazione minima a runtime (oggetti attesi, altrimenti `LN` vuoto). Errore o file assente → app come oggi.
- **Rationale**: a copertura completa il file sarà ~0,8 MB; non deve ritardare l'avvio dal telefono. Prima che arrivi, una "Verifica" mostra la spiegazione attuale (fallback già previsto da FR-016).
- **Alternatives considered**: dentro `Promise.all` come `cards.json` (più semplice, ma rallenta l'avvio con rete lenta); caricamento solo al primo "Verifica" (ritardo visibile proprio quando serve).

## R6. Testo in italiano e inglese nello stesso campo

- **Decision**: campi italiani (`simple`, `req`, `why`, `no`, `idea`, `analogy`, `how`, `traps`, significato delle keyword) e campi inglesi (`kw[].t`, `rule`, `rules`, `sum`, righe dei confronti). Nei testi italiani i termini AWS restano in inglese, eventualmente in `` `codice` `` per i nomi di campi/API. Markup ammesso: solo `**grassetto**` e `` `code` ``, convertiti dall'app dopo l'escape HTML.
- **Rationale**: la lingua ibrida decisa con l'utente; markup minimo per evidenziare il punto che decide senza rischio di HTML iniettato.
- **Alternatives considered**: HTML nei JSON (rischio XSS e incoerenza); Markdown completo (serve un parser).

## R7. Lunghezze (lettura in ~1 minuto dal telefono)

- **Decision** (avvisi in `validate.py`): `simple` ≤ 420 caratteri; `req` ≤ 260; `why` ≤ 320; ogni riga di `no` ≤ 220; `rule` ≤ 160; `kw` 2–5; testo totale della mini-lezione ≤ 1.600 caratteri. Lezione di argomento: `rules` 3–8, `traps` ≥ 2, `sum` 2–8 righe.
- **Rationale**: ~1.600 caratteri ≈ 230 parole ≈ 1 minuto; il dettaglio va nella lezione di argomento e nei confronti (Assumptions della spec). WARN (non ERROR) ma il progetto richiede zero WARN prima di consegnare, quindi sono vincolanti.

## R8. Copertura e domande nuove (FR-014, FR-023)

- **Decision**: `validate.py` stampa `lessons: N/626 · per topic {...}`; l'atlante mostra "Mini-lezioni: N su M domande" per argomento. Le domande con id **maggiore di `q-0626`** (aggiunte dopo questa spec) senza mini-lezione → ERROR (`LESSON_FROM = 627`).
- **Rationale**: misurare l'avanzamento dei blocchi senza generare 500 avvisi; le domande nuove nascono complete.

## R9. Scelta delle domande del blocco 1 (FR-022)

- **Decision**: per ogni argomento almeno 5 domande; ordine di scelta: (1) domande i cui distrattori sono servizi di un confronto (VPC Flow Logs/CloudTrail/CloudWatch, SQS/SNS/EventBridge/Kinesis, EFS/FSx/EBS/S3/Storage Gateway, strategie DR, gateway/interface endpoint, SG/NACL, ElastiCache/DAX/CloudFront, ECS/EKS/Fargate/Lambda, KMS/ACM/Secrets Manager/Parameter Store, RDS/Aurora/DynamoDB); (2) argomenti con più domande (msg 65, s3 57, sec 42, iam 37, edge 36, db 36) fino a ~10 ciascuno; (3) almeno 1 "Choose two" per argomento dove esiste.
- **Rationale**: i confronti rendono subito utili i collegamenti; gli argomenti grandi sono i più frequenti in pratica.

## R11. Glossario: dove vive e come si raggiunge "sempre"

- **Decision**: nuova vista `#gl` con una terza scheda "Glossario" nella barra (`#tabs`: Simulatore · Ripasso · Glossario). In Pratica e Ripassa errori la barra è nascosta: si aggiunge un pulsante "Glossario" nella barra della domanda (`#tbar`), visibile solo quando `S.mode !== "exam"` oppure dopo la consegna. Aprendo il glossario da lì si ricorda la vista di provenienza; il pulsante "← Torna alla domanda" chiama `show(prev)` e `render()` (lo stato `S` è in memoria, la pratica non ha timer). I collegamenti dai testi (mini-lezione, lezione, confronto, FAQ) aprono invece la singola scheda nel pannello sovrapposto (R4).
- **Rationale**: "sempre disponibile" = a un tocco da qualsiasi schermata di studio; durante Esame/Sprint non consegnati resta nascosto (scelta dell'utente: condizioni d'esame reali). Una vista intera serve per ricerca, filtri ed export; il pannello basta per la singola scheda.
- **Alternatives considered**: glossario solo nel pannello (troppo stretto per ricerca/filtri/export); sezione dentro l'atlante (non "sempre disponibile" dalla pratica).

## R12. Schema unico della scheda servizio

- **Decision**: struttura fissa per tutte le schede: `type` (categoria da un elenco chiuso di 11, modello `serverless|managed|self-managed`, ambito `global|regional|az`), `one` (sintesi "→"), `has[]`, `hasnt[]`, `feat[]` (nome, sintesi, alias), `rel[]` (tipo `alt|with|confused|partof` + destinazione), `tips[]`, `map[]` (requisito + percorso), `notes[]`, `topics[]`, `cmp[]`, `refs[]`, `st` (`active|closed`). Le funzionalità chiave restano dentro il servizio (scelta dell'utente), con alias per la ricerca ("flow logs" → Amazon VPC › VPC Flow Logs).
- **Rationale**: lo stesso ordine per ogni servizio è ciò che rende il glossario "un unico schema" di ragionamento; categorie e tipi chiusi rendono possibili filtri, Sintesi raggruppata e validazione.
- **Alternatives considered**: testo libero per scheda (non confrontabile, non filtrabile); funzionalità come schede autonome (decisione dell'utente: dentro il servizio).

## R13. Esportazione

- **Decision**: **Markdown** generato nel browser dai dati già caricati (`Blob` + link di download, nome `saa-glossario-AAAA-MM-GG.md`), con i risultati del filtro corrente o tutto; formato in [contracts/export-md.md](contracts/export-md.md). **Stampa/PDF** con `window.print()` e un foglio `@media print` che mostra solo `#gl`, espande tutte le schede, toglie pulsanti e barre, evita interruzioni dentro una scheda (`break-inside: avoid`).
- **Rationale**: nessuna dipendenza e nessun file generato da tenere allineato; funziona offline; lo stesso generatore produce lo stile dell'esempio (blocchi `text`, frecce allineate, alberi `└──`). Su iOS il download di un Blob apre la condivisione/salvataggio in File, sufficiente per l'uso dal telefono.
- **Alternatives considered**: file `.md` statico generato da uno script Python e pubblicato (doppia fonte, non filtrabile); libreria PDF lato client (dipendenza esterna, peso).

## R14. Allineamento della Sintesi "X → Y"

- **Decision**: per ogni categoria si calcola la lunghezza del nome più lungo e si riempie con spazi prima di `→`, in un blocco monospazio (a schermo `<pre>` con scroll interno; nel Markdown blocco ```` ```text ````). Le funzionalità compaiono indentate sotto il loro servizio.
- **Rationale**: riproduce esattamente lo stile dell'esempio dell'utente.

## R15. Scelta delle schede del blocco 1 e misura della copertura (FR-033, SC-011)

- **Decision**: `validate.py` conta, per ogni servizio con scheda (nome, sigla, nomi e alias delle funzionalità), le domande la cui opzione corretta lo nomina, e stampa: `glossary: N schede · copertura risposte X%` e i 10 servizi più citati **senza** scheda, cercati in una lista di nomi candidati scritta a mano in `validate.py` (`GLOSSARY_CANDIDATES`: nomi ufficiali + forme brevi come "S3 Glacier", "gateway VPC endpoint", "EC2 Auto Scaling"), non con una regex generica. Il blocco 1 si sceglie da questa lista fino a ≥ 40 schede e ≥ 80% di copertura.
- **Rationale**: misura oggettiva e ripetibile di "i servizi più frequenti"; guida i blocchi successivi.

## R10. Uso degli appunti dell'utente e del file di esempio

- **Decision**: il file `SAA-C03_Prompt-.md` dà la struttura (keyword → requisito → qualificatori → distrattori → regola → sintesi) e il confronto "Flow Logs vs CloudTrail vs CloudWatch vs Health vs GuardDuty vs Config vs Traffic Mirroring" come primo confronto (`k-001`), riscritto e verificato. `AWS-EXAMPREP.txt` dà solo il tono ("Trucco per l'esame", frecce keyword → servizio). Nessun fatto copiato senza verifica; alcuni appunti sono inesatti (CloudFront serve anche contenuti dinamici; RDS supporta fino a 15 read replica per MySQL/MariaDB/PostgreSQL) e vanno trattati, se utili, come trappole corrette.
- **Rationale**: decisione dell'utente (spec) + regola delle fonti.
