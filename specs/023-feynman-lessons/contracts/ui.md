# Contratto dell'interfaccia — Spec 023

Testi d'interfaccia in italiano. Tutti i pulsanti/link ≥ 44 px di altezza; a 360 px nessuno scroll orizzontale della pagina; tema chiaro e scuro.

## 1. Mini-lezione (sostituisce il corpo di `#exp` e di `.exp` nella revisione)

Mostrata quando: Pratica e Ripassa errori dopo "Verifica"; revisione di Esame/Sprint dopo la consegna. Mai durante un esame o uno Sprint non consegnato.

```
[esito] Corretta/Sbagliata/Senza risposta · risposta: B          (invariato)
┌ In parole semplici ─────────────────────────┐  .ln-simple
│ testo IT                                     │
└──────────────────────────────────────────────┘
Keyword            .ln-kw   chip EN + significato IT
Cosa chiede davvero .ln-req
Perché B           .ln-why
Perché non le altre .ln-no   una riga per opzione sbagliata:
                     "A · <primi ~50 caratteri dell'opzione>…" + testo
                     la lettera è quella mostrata in questa sessione;
                     l'opzione scelta dall'utente è evidenziata
Regola d'esame     .ln-rule  EN, riquadro evidenziato
Collegamenti       .ln-links pulsanti: "Argomento: <nome>", "Confronta: <titolo>" (uno per cmp),
                             "Flashcard · N" ; poi "Fonte/Fonti" (link esterni, invariati)
```

- Senza mini-lezione (o `learn.json` non ancora caricato/assente): contenuto attuale invariato (spiegazione EN + fonti + riferimento argomento).
- La spiegazione inglese originale non si mostra quando c'è la mini-lezione (evita doppioni); resta nei dati.

## 2. Pannello dei collegamenti `#sheet`

(Mostra anche una singola **scheda del glossario** quando si tocca "Glossario: <servizio>" o un nome di servizio collegato.)

- Si apre con un tocco su "Argomento", "Confronta" o "Flashcard"; `role="dialog"`, `aria-modal="true"`, titolo, pulsante **Chiudi** in alto (≥ 44 px), chiusura anche con Esc e con il tasto Indietro del telefono non richiesta.
- Contenuto:
  - **Argomento**: nome, schema (`diag(topic)`), lezione dell'argomento (§3), punti chiave, fonti.
  - **Confronta**: titolo, tabella a 4 colonne in un contenitore con scroll orizzontale interno (la pagina non scorre), regola, fonti.
  - **Flashcard**: elenco delle carte collegate, fronte e retro visibili; nessun pulsante "Lo sapevo/Da rivedere" (non modifica `saa_cards`).
- Alla chiusura: stessa domanda, stessa posizione di scroll, stessa selezione e stato; il timer dell'esame non è coinvolto (il pannello non è raggiungibile prima della consegna).
- Mentre il pannello è aperto la tastiera A–E e le frecce non agiscono sulla domanda sotto.

## 3. Atlante (Ripasso)

- Ogni scheda argomento: dopo il titolo e la riga della dispensa, sezione **Lezione** (`.ln-topic`): "L'idea", "Un paragone", "Come leggere lo schema" (sopra lo schema esistente), "Regole d'esame" (EN), "Trappole", "Da memorizzare" (EN, monospazio), pulsanti "Confronta: …". Poi punti chiave, link, "Pratica…", "Flashcard…" come oggi.
- Riga di copertura nella scheda: "Mini-lezioni: N su M domande".
- Barra di salto (`#jump`): nuova voce **Confronti** → sezione `#t-cmp` con l'elenco di tutti i confronti; ogni voce apre il pannello (§2).
- Senza `learn.json`: atlante come oggi, nessuna sezione vuota.

## 4. Glossario `#gl`

- **Accesso**: terza scheda "Glossario" in `#tabs`; pulsante "Glossario" in `#tbar` durante Pratica e Ripassa errori e nella revisione dopo la consegna. **Nascosto** durante Esame/Sprint non consegnati (anche i collegamenti "Glossario: …" non compaiono prima della consegna).
- **Ritorno**: se aperto dalla domanda, in alto "← Torna alla domanda" riporta alla stessa domanda con stato invariato.
- **Testata**: campo di ricerca (`type="search"`, ≥ 44 px), filtri Categoria e Argomento (select), contatore "N schede", pulsanti **Esporta Markdown** e **Stampa / PDF**.
- **Sotto-schede**: `Schede` · `Sintesi` · `FAQ` (pulsanti ≥ 44 px, `aria-pressed`).
- **Etichette fisse** (uguali in spec, app ed export): "Trucchi per l'esame" nelle schede; "Sintesi da memorizzare" per la vista del glossario; "Da memorizzare" per la sintesi della lezione di argomento.
- **Schede**: elenco di `<details>` chiusi, titolo = nome + chip categoria/modello/ambito + sintesi; aperta mostra nell'ordine: In una riga · Cosa ha · Cosa non ha (✕) · Funzionalità chiave · Correlazioni (gruppi: Alternative / Si usa con / Spesso confuso con / Fa parte di; ogni voce con scheda è un pulsante che apre quella scheda) · Trucchi per l'esame · Requisito → Servizio → Funzionalità (alberi monospazio `└──`) · Note · Confronti · Fonti. Badge "Not for new customers" se `st: closed`.
- **Ricerca**: su nome, sigla, nomi e alias delle funzionalità, sintesi; le schede trovate tramite funzionalità si aprono con la funzionalità evidenziata.
- **Sintesi**: un blocco monospazio per categoria con le righe allineate `Name  → one`, funzionalità indentate sotto.
- **FAQ**: elenco di `<details>` con domanda, risposta e pulsanti verso schede/confronti.
- **Senza `learn.json`** o con glossario vuoto: la scheda "Glossario" non compare.
- **Stampa**: solo il contenuto del glossario (filtro corrente), tutte le schede espanse, nessuna barra o pulsante, una scheda non viene spezzata tra due pagine se entra in una.

## 5. Accessibilità e tastiera

- Titoli di sezione come elementi di intestazione (`h3`/`h4`) per lo screen reader.
- Pannello: focus sul pulsante Chiudi all'apertura, ritorno al pulsante che l'ha aperto alla chiusura.
- Glossario: la ricerca non intercetta i tasti A–E della domanda (vista diversa); `Esc` svuota la ricerca.
