# UI contract — Spec 027

## Regole generali

- Interfaccia in italiano.
- Domanda e opzioni restano in inglese nel quiz.
- Mobile first:
  - 360 px senza scroll orizzontale della pagina;
  - controlli ≥ 44 px;
  - temi chiaro e scuro, con il fallback `@supports not` dei colori.

## 1. Riga di classificazione (tutte le domande)

In cima alla spiegazione dopo la risposta (`expHTML`), sotto la riga "Corretta / Sbagliata · risposta: …", compare un blocco `<div class="cls">`.

**Testo:**
- formato: `Dominio {n} · {Pilastro} · Task {task}`;
- il pilastro viene dal dominio: 1 Sicurezza, 2 Resilienza, 3 Prestazioni, 4 Costi;
- il testo ha `title` con il titolo ufficiale inglese del dominio (`DN[n]`) e del task (`guide.json`).

**Chip dei pattern:**
- per ogni id in `q.pat`, un pulsante `<button class="chip" data-sh="pat:{id}">`, alto almeno 44 px;
- etichetta: "Pattern: " seguito dal requisito del pattern abbreviato a 60 caratteri;
- al tocco si apre il foglio con la scheda del pattern (requisito, architettura, trappola, servizi, confronti, fonti);
- la scheda riusa `patListHTML` di `learn.js` filtrata sul solo pattern.

**Casi limite:**
- Senza `pat`, compare solo il testo.
- Con `learn.json` non ancora caricato, i chip compaiono al caricamento, come i collegamenti della mini-lezione (stesso hook di `setLearn`).

## 2. Pulsante "Spiegazione di studio"

**Quando compare:** se l'id della domanda è in `study/index.json`, sotto la mini-lezione c'è un pulsante `<button class="btn" data-study="{id}">📖 Spiegazione di studio</button>`, alto almeno 44 px.

**Dove è disponibile:**
- pratica e ripasso, dopo "Verifica";
- revisione di un esame o di uno sprint **consegnato**.

Non è disponibile prima della consegna (`locked()`).

**Al tocco:**
1. si apre subito il foglio (`openSheet`) con il titolo `Spiegazione · {id}` e il messaggio "Caricamento…";
2. parte `fetch("study/{id}.json")`;
3. alla risposta il contenuto viene sostituito.

**In caso di errore:**
- offline e mai vista prima, il foglio mostra "Spiegazione non disponibile offline: aprila una volta con la rete." e un pulsante "Chiudi";
- altri errori: "Spiegazione non disponibile.".

**Cache:** il JSON caricato si tiene in memoria (`STUDY[id]`) per la sessione. Il service worker lo salva per l'uso offline.

## 3. Contenuto del foglio (renderer `studyHTML(q, it, S, L)` in `public/study.js`)

Nell'ordine:

1. **Intestazione** (sempre visibile): AWS Certified Solutions Architect – Associate (SAA-C03), dominio, task, topic, servizio principale, risposta corretta (lettere della sessione), difficoltà.
2. **Verdetto** (sempre visibile, colore `--ok` o `--bad`):
   - con risposta sbagliata: "Hai scelto {lettere scelte} ({testo breve}), la risposta giusta è {lettere}. Il motivo è nella sezione 3.8.";
   - con risposta giusta: "Hai scelto {lettere}: risposta corretta.";
   - senza risposta: "Non hai risposto. La risposta giusta è {lettere}.";
   - con risposta multipla parzialmente giusta: le opzioni scelte giuste e quelle sbagliate in due elenchi.
3. Sezioni in `<details>`, numerate come nell'esempio dell'utente:
   - `1 📘 Traduzione tecnica in italiano`: domanda e opzioni con le lettere della sessione;
   - `2 ✅ Identificazione della risposta corretta` (**aperta**): `ok.why`, tabella `ok.req`, schema `ok.schema` in `<pre>`, esempio, nota;
   - `3 🔍 Analisi guidata`, con le sottosezioni:
     - 3.1 parole chiave (tabella a 3 colonne);
     - 3.2 attributi;
     - 3.3 verbi e requisiti;
     - 3.4 concetti impliciti (tabella);
     - 3.5 sequenza logica (elenco numerato);
     - 3.6 qualificatori e vincoli (tabella opzioni × colonne, una riga per opzione, con le lettere della sessione nell'ordine mostrato);
     - 3.7 analisi dei distrattori (una voce per opzione sbagliata, nell'ordine della sessione; la giusta mostra "Corretta.");
     - 3.8 approfondimento: con risposta sbagliata, l'`an.deep` delle opzioni scelte, **aperto ed evidenziato**, seguito dalle altre opzioni sbagliate in un `<details>` chiuso "Perché non le altre"; con risposta giusta, tutte le voci in un `<details>` chiuso;
     - 3.9 tabella comparativa;
   - `5 🧭 Rule of thumb`: elenco più albero decisionale in `<pre>` (la sezione 4, flashcard, non esiste: la numerazione dell'esempio resta per riconoscerla);
   - `6 ⚠️ Trappole d'esame collegate`;
   - `7 📖 Riferimenti ufficiali AWS`: link esterni, `target=_blank rel=noopener`, alti almeno 44 px;
   - `🎯 Sintesi da memorizzare`: `<pre>`.

**Segnaposto:** `{i}` diventa `<b>{lettera della sessione}</b>`. Senza un oggetto sessione (es. un'apertura senza risposta) si usano le lettere nell'ordine originale.

**Layout:**
- ogni tabella sta in `<div class="tw">` con `overflow-x:auto`;
- `<pre>` ha `overflow-x:auto`, `white-space:pre` e font monospace ridotto;
- a 360 px `document.documentElement.scrollWidth` resta ≤ 360 e lo scroll avviene solo dentro `.tw` e `pre`.

**Accessibilità:**
- `<summary>` alti almeno 44 px;
- la chiusura del foglio riporta il focus sul pulsante "Spiegazione di studio" (comportamento esistente di `openSheet`).

## 4. Domande cancellate

Errori, viste, ripasso spaziato, esami salvati e file importati con id cancellati non provocano errori.

L'esame salvato con un id che non esiste più viene scartato, come già fa la validazione dell'esame salvato.

Nessun messaggio nuovo.
