# Guida alla scrittura delle domande

Le domande devono assomigliare a quelle dell'esame SAA-C03 e insegnare qualcosa anche quando si sbaglia.

## Stile esame
- **Scenario, non definizione.** Un'azienda, un vincolo, una richiesta: "A company runs… must… Which solution meets these requirements?"
- **Lunghezza come all'esame:** 50–90 parole (media della banca ≥ 55; le domande d'esempio ufficiali ne hanno circa 64). Struttura: azienda e contesto → problema o situazione attuale → 2–3 requisiti o vincoli → domanda finale con qualificatore. `validate.py` stampa la media nella riga `scenario:`.
- **Modello di stile di base (spec 014):** il quiz di 20 domande scritto dall'utente (q-0554 – q-0573). Da copiare:
  - frasi brevi e dirette, un fatto per frase: "Traffic arrives in heavy bursts." "The local disks are almost full.";
  - vincoli concreti e misurabili (300 GB per giorno, link da 100 Mbps saturo, 3 Regioni, 10 anni di conservazione) invece di aggettivi generici;
  - domanda finale corta, con il ruolo esplicito: "Which approach should the architect choose?", "Which service fits best?", "Which design guarantees this?", "Which option costs the least?";
  - opzioni come azioni concrete di lunghezza simile ("Mount an Amazon EFS file system on all instances and store uploads there"), con distrattori che sono scelte reali e tipiche (sticky sessions, cron di sincronizzazione, istanza più grande).
  Lo stile si adatta alle regole di questa guida: 50–90 parole per testo, R1–R4 sulle opzioni, fatti verificati sulla doc AWS.
- **Fonti di stile ammesse:** il quiz dell'utente qui sopra, le domande d'esempio ufficiali AWS e la guida d'esame. Mai siti di "dump" come ExamTopics, nemmeno parafrasati: sono domande d'esame trapelate e il regolamento delle certificazioni AWS ne vieta l'uso.
- **Qualificatori espliciti** quando servono: *MOST cost-effective*, *LEAST operational overhead*, *MOST secure*, *highest availability*. Sono loro a decidere tra due risposte tecnicamente valide.
- **Una sola risposta difendibile.** Se due opzioni sono entrambe corrette, aggiungi un vincolo allo scenario.
- **Distrattori reali:** ogni opzione sbagliata è un servizio o una configurazione **che esiste**, usata nel posto sbagliato (es. Vault Lock in governance invece che compliance, AWS RAM per condividere tra Region). Mai funzionalità inventate.
- **Opzioni lunghe come all'esame (spec 037 e 038):** 20–36 parole in due o tre passaggi ("Create … . Configure … , and …"), in inglese e nella traduzione `tr.o`. Restano corte solo le domande su nomi di principi, numeri o stati.
- **Opzioni di lunghezza e tono simili.** La giusta non deve essere la più lunga, la più precisa o l'unica con il nome del servizio completo. `validate.py` lo misura (spec 002):
  - **R1** (risposta singola): WARN se la giusta supera di oltre 1,2 volte la più lunga delle sbagliate.
  - **R2** ("Choose two"): WARN se la più corta delle due giuste supera di oltre 1,2 volte la più lunga delle sbagliate.
  - **R3** (banca): la giusta è l'opzione più lunga in una quota di domande tra il 15% e il 30% (a caso sarebbe circa il 25%). Sotto il 15% l'indizio si rovescia: "scegli la più corta".
  - **R4**: WARN se un distrattore è lungo meno di un terzo della giusta (es. "DAX" contro una frase di 45 caratteri).
  - Un'eccezione motivata va in `LENGTH_OK` dentro `validate.py`, con il motivo.
- **Niente indizi nel testo** (non scrivere "gateway endpoints cannot be used from on premises" se la domanda chiede proprio questo).
- **"Choose two":** 5 opzioni, 2 corrette, testo che termina con "(Choose two.)".
- **Lingua:** inglese, nomi ufficiali dei servizi ("Amazon S3 Glacier Deep Archive", "AWS IAM Identity Center").

## Campi della domanda
- `id`: per una domanda nuova usa il prossimo id libero (lo stampa `python3 tools/validate.py`, es. `q-0261`). Non cambiare mai l'id di una domanda esistente e non riusare l'id di una domanda cancellata.
- `updated`: data di oggi (`YYYY-MM-DD`) quando crei la domanda o ne cambi il significato (testo, opzioni, risposta, spiegazione).
- `refs`: **obbligatorio**. Gli URL della documentazione ufficiale AWS (1–3) che confermano la risposta giusta e i valori citati. Se aggiungi o cambi solo `refs`, `updated` non cambia.
- Formato completo in `docs/SPEC.md` §4.

## Riequilibrare le opzioni di una domanda
1. **Accorcia la giusta**: i dettagli che servono solo a renderla "completa" vanno nella spiegazione; usa il nome breve ufficiale se esiste.
2. **Allunga i distrattori** allo stesso livello di dettaglio: servizio + come lo si userebbe, plausibile ma sbagliato per un motivo preciso.
3. **Verifica** sulla documentazione AWS che la giusta resti giusta e che ogni distrattore sia davvero sbagliato.
4. Aggiorna `refs` e `updated`, poi esegui `validate.py`, `compare_bank.py main` e `check_refs.py`.

Esempio (`q-0241`). Prima: "DynamoDB Standard-Infrequent Access table class" contro "DAX", "Global tables", "Strongly consistent reads". Dopo:
> A. Switch to the DynamoDB Standard-IA table class · B. Add a DAX cluster in front of the table to cache reads · C. Convert the table to a global table in a cheaper Region · D. Switch reads to strongly consistent reads to reduce RCUs

## Spiegazione (campo `explanation`)
1. Perché la risposta corretta soddisfa i requisiti, citando il vincolo decisivo.
2. Perché ciascuna alternativa non va (una frase per distrattore).
3. Se un valore è cambiato di recente: nota finale con data e fonte, applicando la regola dei 3 mesi.

## Verifica dei fatti
- Fonte ufficiale per ogni numero o limite (docs.aws.amazon.com, pagine prodotto e prezzi aws.amazon.com, What's New).
- Controlla che il servizio non sia dismesso o chiuso ai nuovi clienti.
- Esegui `python3 tools/validate.py` e risolvi errori e nuovi WARN.
- Esegui `python3 tools/check_refs.py`: docs.aws.amazon.com risponde 200 anche per le pagine che non esistono (una pagina di reindirizzamento), quindi un URL va controllato, non solo aperto.
- Se hai modificato domande esistenti: `python3 tools/compare_bank.py main` (stessi id, risposte, dominio e argomento).

## Esempio buono
> A company must copy 200 TB from an on-premises NFS share to Amazon S3 over its 10 Gbps Direct Connect link, with scheduling, integrity checks and minimal scripting. What should be used?
> A. AWS DataSync · B. A custom rsync script on EC2 · C. AWS Storage Gateway Tape Gateway · D. S3 Transfer Acceleration

Scenario concreto, vincoli che escludono le alternative, opzioni brevi e tutte reali.

## Mini-lezioni, lezioni, confronti e glossario (spec 023)
Il materiale didattico sta in `public/learn.json`; formato e limiti in `specs/023-feynman-lessons/data-model.md`, controlli in `tools/learn_check.py`.

**Metodo Feynman:** spiega il concetto che decide la domanda come a chi non conosce AWS, con un paragone quotidiano quando aiuta ("Flow Logs è il tabulato del centralino, non la registrazione della telefonata"). Niente gergo non spiegato.

**Lingua:** spiegazioni in italiano, con i termini AWS in inglese; keyword (`kw.t`), qualificatori, `rule`, `rules`, `sum`, righe dei confronti e fatti del glossario (`one`, `has`, `hasnt`, `feat`) in inglese. Mai tradurre domanda e opzioni. Markup: solo `**grassetto**` e `` `codice` ``.

**Mini-lezione** (lettura in circa un minuto, massimo 1.600 caratteri):
1. `simple` – il concetto in parole semplici (≤ 420).
2. `kw` – 2–5 keyword copiate dalla domanda (il controllo le cerca nel testo), ognuna con cosa segnala.
3. `req` – cosa chiede davvero, citando il qualificatore in maiuscolo se c'è (MOST, LEAST…).
4. `why` – perché la risposta giusta (per "Choose two" entrambe).
5. `no` – una riga per **ogni** opzione sbagliata, chiave = indice in `options` (mai la lettera): di' quale confusione sfrutta il distrattore ("confonde **API auditing** con **network logging**").
6. `rule` – una regola riusabile in inglese, "requisito → servizio".
7. Collegamenti: `cmp` (confronti), `gl` (schede del glossario). La scheda dell'argomento è sempre collegata.

**Dopo aver modificato una domanda** che ha una mini-lezione, `validate.py` dà errore "da rileggere": rileggi e correggi la mini-lezione, poi `python3 tools/lesson_stamp.py q-NNNN`. Le domande nuove (da `q-0627`) nascono con la mini-lezione.

**Glossario:** una scheda per servizio, sempre con le stesse sezioni (tipo, sintesi "X → Y", cosa ha, cosa non ha, funzionalità con alias per la ricerca, correlazioni `alt`/`with`/`confused`/`partof`, trucchi, almeno un mapping requisito → servizio → funzionalità, fonti). I servizi chiusi ai nuovi clienti hanno `st: "closed"` e non compaiono mai come scelta nei trucchi. `validate.py` stampa i servizi più citati nelle risposte che non hanno ancora una scheda.

**Fonti:** gli appunti personali e il materiale d'esempio danno lo stile, mai i fatti: ogni fatto va verificato sulla documentazione AWS e i `refs` passano `check_refs.py`.

## Tipo di ragionamento, qualificatore e formato (spec 024)
- **`kind`**: `service` (scegli il servizio), `qualifier` (più soluzioni funzionano, decide il qualificatore), `config` (leggere o correggere una policy, una regola, un CIDR, una route table, un parametro: l'elemento deve comparire nel testo), `troubleshoot` (un malfunzionamento osservato da spiegare o correggere), `migration` (on-premises, ibrido, migrazione), `concept` (principi, comportamento di un servizio).
- **`qual`**: la formula deve essere nel testo, di solito nella frase finale (MOST cost-effective, LEAST operational overhead, MOST secure, highly available, best performance / MOST improve, fastest / fewest changes); "MOST likely cause" non è un qualificatore. Senza formula: `none`.
- **Choose three**: 3 risposte giuste su 6 opzioni, testo con "(Choose three.)"; mini-lezione con una riga per ognuna delle 3 opzioni sbagliate.
- Proposte automatiche con `python3 tools/classify.py --propose`, poi revisione a mano; `validate.py` segnala le incoerenze.

## Task statement della guida d'esame (spec 026)
- **`task`**: il task statement della exam guide **inglese** che la domanda allena, es. `"3.5"` (Determine high-performing data ingestion and transformation solutions); deve appartenere al dominio della domanda. Elenco e titoli in `public/guide.json`.
- Quando una domanda tocca due task, scegli quello della **richiesta principale**, cioè quello che decide la risposta giusta (es. un costo di rete → 4.4 anche se c'è un database).
- Proposta automatica per le domande senza task: `python3 tools/classify.py --tasks` (regole in `tools/tasks.py`), poi rileggi i casi segnalati come incerti.
- **Copertura:** `validate.py` stampa le domande per task e avvisa se un task scende sotto 15 domande, se un concetto di `guide.json` ha meno domande del suo minimo o se un servizio in scope attivo non è mai risposta giusta. Un nuovo blocco di domande parte da questi avvisi; un servizio che non va consigliato (dismesso, chiuso ai nuovi clienti, non più venduto da AWS) diventa `status: "exception"` con il motivo in `why`.
- Quando AWS aggiorna la guida: rileggi le pagine inglesi, aggiorna `guide.json` (`read` con la nuova data) e lascia che `validate.py` mostri cosa manca.

## Spiegazione di studio e pattern (spec 027)
- **Obbligatoria per ogni domanda:** `public/study/q-NNNN.json`, scritta a mano in **italiano** (keyword originali in inglese). Una domanda nuova senza spiegazione fa fallire `validate.py`; dopo aver aggiunto un file: `python3 tools/study_check.py --index`.
- **Sezioni:** `main` (servizio o concetto principale), `topics`, `diff` (base, intermedia, avanzata), `tr` (traduzione tecnica di domanda e opzioni, stesso numero di opzioni; nelle multi-answer "(Scegline due.)" o "(Scegline tre.)"), `ok` (`why`, `req` requisito → soluzione, `schema`, `example`, `note`), `an` (`kw` [originale, traduzione, indicazione], `attr`, `verbs`, `impl`, `steps`, `matrix` con una riga per opzione, `no` e `deep` con una voce per ogni opzione sbagliata, `cmp` con almeno 3 righe), `rules`, `tree`, `traps`, `refs` (solo docs.aws.amazon.com o aws.amazon.com), `sum`.
- **Segnaposto:** le opzioni si citano solo con `{i}`, l'indice originale in `options`; mai "A.", "B." (l'app mescola l'ordine e `study_check.py` avvisa se trova una lettera isolata).
- **Lunghezze e forma:** righe di `schema` al massimo 60 caratteri (telefono); ogni keyword originale di `kw` deve essere un pezzo esatto del testo della domanda.
- **Regola dei 3 mesi e fonti:** come per le domande; le novità recenti vanno solo in `note`.
- **Modifiche:** se cambi una domanda che ha una spiegazione, rileggila e poi `python3 tools/study_stamp.py q-NNNN` (aggiorna l'impronta `h`).
- **`pat`:** 1–2 id di pattern (`p-NNN` in `learn.json`) per domanda, proposti con `python3 tools/patterns.py --propose` e rivisti a mano. Un pattern nuovo ha bisogno della sua voce in `tools/pattern_diagrams.py` e del PNG rigenerato.

## Contenuti open con licenza MIT (spec 025)
- Dal repository open SAA-C03 (MIT) si prende solo il **concetto** che manca: la domanda si riscrive in stile d'esame, con scenario, opzioni bilanciate e fatti riverificati sulla doc AWS; se il repository e la doc non concordano, vale la doc.
- La domanda derivata porta `"origin": "mit-saa-c03"`: sotto le fonti compare "Adattata da: repository open SAA-C03 (MIT)" con link a `credits.txt`.
- Le domande del repository non sono materiale protetto come i set commerciali, ma la regola resta: niente copie, solo contenuti riscritti.

## Materiale di terzi e originalità
I set di pratica commerciali e i libri servono solo a capire **quali concetti e quali tipi** mancano: mai riprendere testo, scenario o opzioni. Prima del commit: `python3 tools/originality.py "exam prep 11/exam prep 11" <id nuovi>` → 0 casi (sequenze di 10 parole condivise > 2 o Jaccard ≥ 0,25 = da riscrivere).
