# UI contract — Spec 026

Interfaccia in italiano; titoli dei task in inglese (ufficiali). Mobile first: 360 px senza scroll orizzontale, controlli ≥ 44 px, temi chiaro e scuro.

## Filtro "Task" nella pratica

- Nuovo `<select id="pTask" aria-label="Task della guida">` dopo `pKind`: prima voce "Tutti i task", poi 14 voci `"{id} · {title}"` da `guide.json`, raggruppate per dominio (`<optgroup label="Dominio N">`).
- Scegliere un task imposta `pDom` al suo dominio; scegliere un dominio diverso azzera `pTask`.
- `startPrac()` filtra anche per `task`; con un task scelto e nessun argomento, propone tutte le domande del task (prima quelle non viste, come oggi).
- Il testo lungo di un'opzione si tronca con i puntini nel controllo chiuso; il menu nativo del telefono mostra il titolo intero.

## Sezione "Task della guida" nelle statistiche e nel pannello "Pronto all'esame?"

- Blocco `#tasks` (stesso stile delle barre di `#kinds`): una riga per task con almeno 5 risposte: `"{id} {title}"`, `"{c}/{n} · {p}%"`, barra rossa sotto il 70%.
- Sotto la riga del task più debole (≥ 10 risposte e sotto il 70%): pulsante `Pratica su questo task` con `data-task="{id}"` → avvia la pratica sul task.
- Nel pannello "Pronto all'esame?", dentro il piano del giorno, la voce della pratica mirata usa il task più debole quando esiste (azione `task:{id}`), altrimenti resta l'argomento più debole come oggi.
- Durante un esame o uno Sprint in corso i pulsanti `data-task` non sono raggiungibili (stesse regole di `data-kind`).

## Domanda

- Il tag del tipo (spec 024) resta; nessun nuovo tag obbligatorio. Nella spiegazione, accanto alla riga delle fonti, `Task {id}` in testo piccolo (facoltativo, solo se non rompe i 360 px).
