# Research: Spiegazione di studio completa e pulizia dei servizi fuori scope

Decisioni prese per il piano della spec 027. Ogni voce: **Decisione**, **Motivo**, **Alternative scartate**.

## R1 — Elenco dei servizi fuori scope

**Decisione**: `public/guide.json` riceve la chiave `outscope`, che contiene:
- `url`: la pagina inglese `saa-03-out-of-scope-services.html`;
- `read`: `2026-12-12`;
- `items`: una voce per servizio, con `name` (nome ufficiale), `cat` (categoria della pagina), `re` (regex di riconoscimento) e un `note` facoltativo.

Kendra non è in nessuno dei due elenchi ufficiali. Entra in `items` con `note: "not listed in either list; unrelated to the exam job role"`.

Regex volutamente strette, per non colpire concetti leciti:

| Voce | Regex | Perché |
|---|---|---|
| AWS CDK | `\bCDK\b\|Cloud Development Kit` | |
| AWS Tools and SDKs | `AWS Tools and SDKs` | La credential chain dell'SDK in q-0591 ("uses the AWS SDK for Java") è un concetto IAM, non il prodotto. |
| IoT | `AWS IoT\|IoT Core\|IoT Greengrass\|IoT SiteWise\|IoT Analytics` | Nelle storie "IoT devices" è uno scenario, non un servizio. |
| Elemental | `Elemental\|MediaConvert\|MediaLive\|MediaPackage\|MediaTailor\|MediaConnect` | |
| Deep Learning | `Deep Learning AMI\|Deep Learning Containers\|DLAMI` | |
| FIS | `Fault Injection\|AWS FIS\b` | |

Le altre voci della pagina usano il loro nome ufficiale come regex.

**Controllo** (`tools/guide_check.py`, chiamato da `validate.py`):
- regex che corrisponde in un'opzione giusta → `ERROR`;
- regex che corrisponde in un distrattore → `WARN`;
- regex che corrisponde nel testo della domanda → `WARN` (lo scenario non deve nominare servizi fuori scope).

**Motivo**: la guida è già la fonte unica per task, concetti e servizi (spec 026). Le regex strette evitano falsi positivi.

**Alternative scartate**:
- Una lista dentro `validate.py`: duplica la fonte.
- Togliere ogni menzione di "SDK" o "IoT": colpirebbe concetti d'esame leciti.

## R2 — Domande sostitutive e distrattori

**Decisione**: sei domande nuove, da `q-0965`, sostituiscono q-0155, q-0212, q-0363, q-0378, q-0518 e q-0519. Ognuna resta nello stesso dominio, task e argomento e ha una risposta su un servizio in scope:

| Vecchia | Dominio/task | Idea della sostituta (da rifinire in scrittura) |
|---|---|---|
| q-0155 (DR, ricreare lo stack, "o CDK") | 2.2 | CloudFormation: lo stesso template, con parametri per Region, ricrea lo stack nella Region di DR. |
| q-0212 (IaC in TypeScript, CDK) | 2.1 | Service Catalog: portfolio di prodotti CloudFormation approvati, self-service per i team. |
| q-0363 (service discovery, Cloud Map) | 2.1 | Comunicazione tra microservizi tramite ALB interno con path routing e record Route 53 in una private hosted zone. |
| q-0378 (prova di perdita di un'AZ, FIS) | 2.2 | Static stability: Auto Scaling group su più AZ dimensionato per perdere un'AZ, con ELB health checks. |
| q-0518 (raccomandazioni, Personalize) | 3.x / data | SageMaker AI per addestrare e servire un modello sui dati dell'azienda. In alternativa Comprehend, scelto in scrittura sui task deficitari. |
| q-0519 (ricerca intelligente, Kendra) | 3.x / data | OpenSearch Service per la ricerca full-text sui documenti, con Textract per estrarre il testo dai PDF scansionati. |

Le vecchie si **cancellano** da `bank.json` e da `learn.json` (mini-lezioni). I loro id non si riusano: l'id più alto resta tracciato da `validate.py`, che stampa il prossimo id libero.

Distrattori fuori scope da sostituire con distrattori in scope plausibili, senza toccare risposte, dominio e argomento:

| Domanda | Distrattore fuori scope |
|---|---|
| q-0213 | Lightsail |
| q-0272 | AWS CDK |
| q-0485 | Kendra |
| q-0906 | CodeArtifact |
| q-0907 | CodeDeploy |

`compare_bank.py main` resta OK su tutte le domande non cancellate: le risposte non cambiano, solo il testo delle opzioni. Le domande cancellate risultano "rimosse" nel confronto: si accetta.

**Progressi**: l'app filtra già gli id sconosciuti in errori, viste, import (`BY_ID[id]`) e ripresa dell'esame (`validSaved` rifiuta un esame con un id sconosciuto e ne fa partire uno nuovo). Basta un test che lo dimostri, senza codice nuovo.

**Alternative scartate**: correggere le 6 domande mantenendo l'id. L'utente ha scelto la riscrittura con id nuovi: il cambio di risposta giusta cambierebbe il significato degli errori salvati.

## R3 — Verifica di tutta la banca

**Decisione**:
1. Uno script mette nello scratchpad le domande di un argomento **senza le risposte**: testo, opzioni, "(Choose two/three.)".
2. Per ogni domanda scrivo la mia risposta e una nota sul ragionamento.
3. Uno script confronta le mie risposte con le registrate.
4. Ogni disaccordo si risolve **sulla documentazione AWS ufficiale in inglese**. Ne nasce una correzione (domanda, spiegazione, refs) oppure la conferma della risposta registrata, con la fonte.

Il registro sta in `specs/027-study-explanations/verification.md`, una tabella per argomento. Le domande confermate hanno esito `OK`, le altre `corretta` o `sostituita`, con modifica e fonte.

Le correzioni a domande con mini-lezione richiedono la rilettura (`lesson_stamp.py`) e `compare_bank.py`. Una correzione che **cambia la risposta giusta** è un'eccezione documentata nel registro e nel commit.

La verifica di un argomento precede la scrittura delle sue spiegazioni: una spiegazione si scrive solo su una domanda verificata.

**Motivo**: rispondere senza vedere la soluzione è la verifica che l'utente chiede, e rende confrontabile il risultato.

**Alternative scartate**: rilettura con la risposta visibile, che dà una conferma troppo facile.

## R4 — Pilastro

**Decisione**: il pilastro si **calcola dal dominio**. Non c'è un campo nuovo.

| Dominio | Pilastro | Titolo ufficiale |
|---|---|---|
| 1 | Sicurezza | Design Secure Architectures |
| 2 | Resilienza | Design Resilient Architectures |
| 3 | Prestazioni | Design High-Performing Architectures |
| 4 | Costi | Design Cost-Optimized Architectures |

Il caso ambiguo (es. costo + alta disponibilità) si spiega nella sezione "sequenza logica" della spiegazione di studio. Il dominio della domanda resta la classificazione ufficiale.

**Motivo**: l'assunzione della spec lega il pilastro al dominio. Un campo in più andrebbe tenuto coerente senza dare informazione nuova.

**Alternative scartate**: un campo `pillar` libero, ridondante e a rischio di contraddire il dominio.

## R5 — Pattern d'esame collegati alle domande

**Decisione**:
- `bank.json` riceve il campo facoltativo **`pat`**: lista di 1–2 id `p-NNN`.
- Uno strumento `tools/patterns.py --propose` suggerisce i pattern. Il punteggio somma la sovrapposizione tra:
  - servizi del pattern (`svc`) e chiavi del glossario della mini-lezione (`gl`);
  - confronti del pattern (`cmp`) e confronti della mini-lezione (`cmp`);
  - parole del requisito del pattern (`req`) e testo della domanda.
- Le proposte si rivedono a mano.

I 49 pattern attuali non bastano a coprire l'80% delle domande in modo sensato. Si aggiungono **pattern nuovi** (`p-050`…) dove un gruppo di domande condivide la stessa coppia requisito → architettura. Valgono le regole della spec 023/025: `req` e `arch` in inglese, `trap` in italiano, `svc`, `cmp` e `refs` verificati.

Per `validate.py`:
- `pat` deve esistere;
- la riga di copertura "pattern: N/764 domande" è informativa;
- l'avviso sotto l'80% si attiva con un flag `PAT_WARN`, a fine lavoro (come `TASK_REQUIRED` nella spec 026).

**Motivo**: il pattern è il ponte tra "riconosco la domanda" e "so cosa rispondere", cioè l'obiettivo dell'utente. Proporre in automatico e rivedere a mano ha funzionato per `kind` e `task`.

**Alternative scartate**:
- Pattern dentro `learn.json`: `pat` è una classificazione della domanda come `task` e `kind`, quindi sta in `bank.json`.
- Un pattern per ogni domanda: non sarebbe più un pattern.

## R6 — Dove stanno le spiegazioni di studio

**Decisione**:
- **Un file per domanda**: `public/study/q-NNNN.json`.
- **Un indice leggero**: `public/study/index.json`, con `{"ids": [...], "n": N}` (circa 10 KB a pieno regime).

L'app carica l'indice insieme a `learn.json`, senza ritardare l'avvio, per sapere quali domande hanno la spiegazione. Il file della domanda si scarica **solo al tocco** su "Spiegazione di studio".

Il service worker è network-first e salva in cache ogni GET dello stesso sito. Quindi una spiegazione aperta una volta resta disponibile offline, senza logica nuova. `study/index.json` entra in `SHELL` (`VERSION` → `saa-v8`).

**Motivo**:
- 764 × ~6 KB ≈ 4,5 MB: dentro `learn.json` raddoppierebbe il primo download sul telefono (SC-005).
- File per domanda: download minimo (~6 KB per tocco), validazione e diff semplici, scrittura a blocchi senza conflitti.

**Alternative scartate**:
- Un file per argomento (100–300 KB): scarica molto per leggere una sola spiegazione.
- Tutto in `learn.json`: viola SC-005.
- Fetch senza indice con fallback su 404: offline non distingue "non esiste" da "non in cache", e fa una richiesta per ogni risposta.

## R7 — Formato strutturato e lettere delle opzioni

**Decisione**: la spiegazione è un JSON **strutturato**, non testo libero. Il formato è in [data-model.md](data-model.md).

L'app mescola le opzioni a ogni sessione e mostra le lettere della sessione (`L[it.o.indexOf(k)]`). Per questo il testo **non scrive mai A/B/C/D**:
- le opzioni si citano con il segnaposto `{0}`…`{5}` (indice originale);
- l'app li sostituisce con la lettera mostrata in quella sessione;
- le tabelle per opzione usano l'indice come chiave.

Il testo usa il Markdown minimo già supportato da `md()` di `learn.js` (grassetto, codice). Schemi e alberi decisionali sono testo preformattato.

**Motivo**:
- la struttura permette la validazione delle sezioni obbligatorie (FR-018) e un rendering uniforme a 360 px;
- i segnaposto tengono la spiegazione coerente con le lettere viste dall'utente.

**Alternative scartate**:
- Markdown libero con lettere fisse: le lettere sarebbero sbagliate in ogni sessione mescolata, e la struttura non sarebbe validabile.

## R8 — Dove si vede nell'app

**Decisione**:
- Dopo la risposta (pratica, ripasso e revisione d'esame consegnato) la spiegazione corta mostra in cima una **riga di classificazione**: `Dominio N · Pilastro · Task N.N`, più uno o due chip del pattern, ciascuno di almeno 44 px, che aprono la scheda del pattern.
- Sotto, come oggi, la mini-lezione.
- Se la domanda ha la spiegazione completa, compare un pulsante **"Spiegazione di studio"** (≥ 44 px) che la apre nel **foglio** già usato da glossario e confronti (`openSheet`). L'ultima scelta dell'utente (`it.sel`) passa al renderer.

Questo cambia l'assunzione della spec "la spiegazione completa sostituisce la mini-lezione": la mini-lezione resta in vista, come lettura rapida dopo ogni domanda, e la completa è un tocco in più. La spec viene aggiornata.

Nel foglio:
- intestazione e verdetto sono sempre visibili;
- ogni sezione è un `<details>`; aperte di default la 2 (risposta corretta) e, se la risposta è sbagliata, l'approfondimento sull'opzione scelta;
- tabelle in un contenitore `overflow-x:auto`, schemi in `<pre>` scorrevole;
- il foglio stesso non scorre in orizzontale.

Prima della consegna di esame e sprint, la spiegazione di studio non è disponibile, come le lezioni (regola della spec 023, `locked()`).

**Motivo**:
- 6.000 caratteri sotto ogni domanda rallenterebbero la pratica: chi risponde bene vuole andare avanti;
- il foglio esiste già, ha il ritorno del focus e il test di accessibilità;
- le sezioni chiuse rendono leggibile un testo lungo sul telefono.

**Alternative scartate**:
- Sostituire la mini-lezione in linea: troppo lungo per ogni domanda.
- Una pagina separata: perde il contesto della risposta.

## R9 — Impronte, controlli e avanzamento

**Decisione**:
- **`tools/study_check.py`**, chiamato da `validate.py`, controlla ogni file:
  - lo schema (sezioni obbligatorie, un'analisi e un approfondimento per ogni opzione sbagliata, nessuna chiave per le opzioni giuste in `no` e `deep`);
  - i segnaposto (indici validi);
  - `refs` (solo `docs.aws.amazon.com` e `aws.amazon.com`);
  - l'assenza di chiavi `flash`/`cards`;
  - i limiti di lunghezza: totale ≤ 12.000 caratteri, celle di tabella ≤ 200;
  - la coerenza con l'indice (ogni file è nell'indice e viceversa; `index.json` si rigenera con `--index`).

  Stampa la riga `study: N/764`, con il dettaglio per argomento.
- **`tools/study_stamp.py`** è identico a `lesson_stamp.py`:
  - l'impronta è `h`, lo SHA-1 abbreviato di domanda, opzioni e risposte;
  - senza argomenti elenca le spiegazioni da rileggere;
  - con gli id le marca come rilette.
- Le domande dalla `q-0965` in poi **devono** avere la spiegazione (FR-020): `ERROR`.
- `check_refs.py` legge anche `public/study/*.json`.

**Motivo**: stesso modello delle mini-lezioni, già collaudato su 764 domande.

## R10 — Scrittura delle spiegazioni a blocchi

**Decisione**:
- Uno strumento nello scratchpad (come `ml_lib.py`) scrive i file da un blocco Python per argomento:
  - non sovrascrive i file esistenti;
  - calcola `h` e `updated`;
  - rigenera l'indice;
  - lancia `study_check.py`.
- Si fa un commit per ogni argomento.

**Ordine**:
1. argomenti con più domande nei domini più pesanti (1 e 2);
2. poi il 3, poi il 4;
3. all'interno di un dominio, prima gli argomenti con più domande.

Se l'utente esporta i progressi, l'ordine si aggiorna mettendo prima gli argomenti con più errori.

Le domande senza spiegazione mostrano la mini-lezione (FR-016).

**Motivo**: avanzamento misurabile e rilasciabile a ogni blocco.

**Budget**: ~25–40 spiegazioni per sessione, quindi 20–30 sessioni per le 764. **US1 e US2 si pubblicano prima**, con il sì dell'utente.
