# Spec 022 — Tempo per domanda e modalità Sprint

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/question-timing`) |
| Data | 2026-12-08 |
| Backlog | SPEC.md §6, Fase 2 |
| Dipende da | spec 012 (modalità esame), spec 018 (domande viste) |

## 1. Problema
All'esame ci sono circa 2 minuti a domanda (130 minuti per 65 domande) e gli scenari lunghi consumano tempo. L'app mostrava solo il tempo totale usato: non si vedeva su quali domande se ne perde troppo, e per allenare il ritmo bisognava fare un esame intero da 130 minuti.

## 2. Comportamento
**Tempo per domanda.** Il cronometro corre mentre una domanda è sullo schermo:
- in esame e Sprint, a ogni visita della domanda (anche tornandoci dalla revisione); non corre sulla pagina di revisione;
- in pratica e ripasso, solo fino a "Verifica": il tempo per leggere la spiegazione non conta;
- si ferma con l'app in background; un singolo tratto vale al massimo 10 minuti (`STRETCH_MS`), così un telefono lasciato acceso non falsa i dati.

**Risultato.** Sezione "Tempo": media a domanda (confronto con i 2:00 dell'esame), quante domande hanno superato i 2 minuti, le 5 più lente come pulsanti che portano alla domanda nella revisione. Ogni domanda della revisione ha il tag "⏱ m:ss". Nuovo filtro "Più lente" (le 10 più lente, in ordine).

**Revisione prima della consegna.** Se ci sono domande senza risposta, mostra il tempo rimasto e quanto ne resta per ciascuna.

**Sprint.** Pulsante "Sprint · 10 domande in 20 min" nella card dell'esame: 10 domande da tutti i domini, prima quelle mai viste, con le stesse regole dell'esame (niente indizi, segnalazioni, revisione, consegna, ripresa dopo una chiusura: "Sprint in corso"). Nello storico appare come "Sprint": non conta nella media degli ultimi 3 esami del pannello "Pronto all'esame?" (spec 020). Il timer diventa rosso nell'ultimo quarto del tempo (sotto i 10 minuti nell'esame completo).

## 3. Dati
- `saa_exam` (spec 012) ha tre campi opzionali: `k` (`"exam"` o `"sprint"`), `dur` (durata in ms), `ms` per ogni domanda. Un esame salvato prima di questa spec si riprende come esame completo da 130 minuti.
- Il tempo per domanda non va nello storico né nei progressi esportati: serve solo nel risultato del tentativo.

## 4. Criteri di accettazione
- [x] Nuovo `tests/timing_test.py` (360 px, tema chiaro e scuro): Sprint con 10 domande e timer 20:00 senza indizi; `k` e `dur` in `saa_exam`; tempo della prima domanda salvato (circa 1,5 s) e conservato dopo il ricaricamento ("Sprint in corso"); sezione "Tempo" e filtro "Più lente"; pulsante di una domanda lenta che mostra tutte le domande; storico "Sprint"; in pratica il tempo dopo "Verifica" non conta; pulsanti alti almeno 44 px; nessuno scroll orizzontale.
- [x] Smoke, migration, PWA, progress, exam, sync, study, ready e flashcard test → OK.
