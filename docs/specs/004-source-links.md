# Spec 004 — Link "Fonte" sotto la spiegazione

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/source-links`) |
| Data | 2026-12-05 |
| Backlog | SPEC.md §6, Fase 1 (voce aggiunta con la spec 003) |
| Dipende da | spec 003 (`refs` obbligatorio per ogni domanda) |

## 1. Problema
Ogni domanda ha ora i suoi `refs`, ma l'app non li mostra: sotto la spiegazione ci sono solo i link generici dell'argomento (dentro "Diagram and review notes"). Chi sbaglia una domanda non ha un modo diretto per leggere la pagina AWS che conferma la risposta.

## 2. Obiettivi
1. Dopo la verifica (pratica) e nella revisione (esame e ripasso), sotto la spiegazione compare la riga **"Fonte"** con un link per ogni URL in `refs`.
2. I link si aprono in una nuova scheda (`target="_blank" rel="noopener"`).
3. Mobile first: target touch ≥ 44 px, nessuno scroll orizzontale a 360 px anche con gli URL più lunghi, leggibile in tema chiaro e scuro.

## 3. Non obiettivi
- Nessun titolo di pagina salvato nei dati: l'etichetta si ricava dall'URL (§4.2). Salvare i titoli richiederebbe un nuovo campo e una spec a parte.
- Non cambiano i link dell'argomento in "Diagram and review notes".
- Nessuna modifica a `bank.json`, a `localStorage` o al flusso dell'esame (in esame la spiegazione resta visibile solo nella revisione finale, come oggi).

## 4. Soluzione
### 4.1 Interfaccia
In `expHTML`, tra la spiegazione e il blocco dell'argomento:
```
Fonte: lambda › configuration-memory ↗   aws.amazon.com › lambda/pricing ↗
```
Etichetta "Fonte" se c'è un solo URL, "Fonti" se sono più di uno (interfaccia in italiano, CLAUDE.md).

### 4.2 Etichetta del link
Funzione `srcLabel(url)`:
- `docs.aws.amazon.com/<servizio>/…/<pagina>.html` → `<servizio> › <pagina>` (es. `lambda › configuration-memory`);
- `aws.amazon.com/<percorso>/` → `aws.amazon.com › <percorso>`;
- `#anchor` e query ignorati; se l'URL non si può leggere, si mostra l'host.
Il testo si spezza dove serve (`overflow-wrap:anywhere`).

### 4.3 Stile
Classe `.src` dentro `.exp`: link in `inline-flex`, `min-height:44px`, colore `--co2` già usato per i link (contrasto già verificato nei due temi).

### 4.4 Sicurezza
URL ed etichetta passano da `esc()`. `validate.py` ammette solo URL `https` su docs.aws.amazon.com e aws.amazon.com, quindi nessun `javascript:` può arrivare all'attributo `href`.

## 5. Test
`tests/smoke_test.py`, per ogni tema:
- dopo "Verifica" esiste `#exp .src` con almeno un link `https`, `target="_blank"` e `rel` che contiene `noopener`;
- ogni link della riga Fonte è alto almeno 44 px;
- a 360 px: aggiungendo alla riga Fonte un link con il testo dell'URL più lungo della banca (più lungo di qualsiasi etichetta), né la riga né il riquadro superano la larghezza disponibile;
- nessuno scroll orizzontale della pagina a 360 px.

## 6. Criteri di accettazione
- [x] Riga Fonte visibile in pratica dopo la verifica, nella revisione dell'esame e nel ripasso errori.
- [x] Smoke test (con i controlli di §5) e migration test → OK.
- [x] `validate.py` → OK.
- [x] Prova a 360 px in tema chiaro e scuro: link leggibili e toccabili.
- [x] SPEC.md aggiornato (§3 funzioni, §6 backlog).

## 7. Note di implementazione
- `srcLabel` e `srcHTML` in `index.html`, accanto a `expHTML`; stile `.exp .src`. Etichette di esempio: `acm › acm-overview`, `aws.amazon.com › certificate-manager/pricing`.
- Il test a 360 px non poteva chiamare `srcHTML` per ogni domanda: il codice dell'app è racchiuso in un blocco `{ … }` e non espone funzioni globali, e non si sono aggiunti agganci per i test. Usa invece il caso peggiore (l'URL più lungo, scritto per intero).
- Prova di mutazione: con `white-space:nowrap` e `min-height:20px` lo smoke test fallisce (18 errori: link alti 22 px, riga larga 961 px su 292). Con il CSS corretto passa.
- Screenshot a 360 px in tema chiaro e scuro controllati: link leggibili, vanno a capo dentro il riquadro.
- La riga usa `expHTML`, quindi compare in pratica (dopo "Verifica"), nella revisione dell'esame e nel ripasso errori.

