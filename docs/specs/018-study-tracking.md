# Spec 018 — Domande viste, ripasso spaziato e risposte non sicure

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/study-tracking`) |
| Data | 2026-12-08 |
| Backlog | SPEC.md §6, Fase 2 |
| Dipende da | spec 001 (id stabili), spec 009 (esporta/importa), spec 012 (modalità esame) |

## 1. Problema
A tre settimane dall'esame, l'app misurava la preparazione in modo troppo ottimista:
- esame e pratica pescavano a caso tra tutte le 586 domande: ripetendo domande già viste, il punteggio sale perché si ricorda la risposta;
- una domanda usciva da "Ripassa errori" alla prima risposta giusta, anche se indovinata;
- una risposta giusta data tirando a indovinare contava come una risposta saputa.

## 2. Obiettivi
1. **Domande viste.** Per ogni domanda si salva quante volte è stata risposta e se la prima risposta era giusta. Esame (per dominio) e pratica scelgono prima le domande viste meno volte, in ordine casuale.
2. **Copertura in home.** Riquadro "Copertura della banca": domande viste su totale e "Giuste al primo tentativo" (rossa sotto il 70%), l'indicatore più affidabile della preparazione.
3. **Punteggio sulle domande nuove.** Nel risultato, se il tentativo mescola domande viste e nuove: "mai viste prima: c/n (%)". Salvato nello storico (campo `u`).
4. **Ripasso spaziato.** Una domanda entra in "Ripassa errori" con una risposta sbagliata (o senza risposta all'esame) ed esce dopo **2 risposte giuste e sicure in giorni diversi** (`OUT` in `app.js`). Il ripasso propone prima le domande non ancora ripassate oggi; la home mostra quante sono.
5. **"Non sono sicuro".** In pratica e ripasso il pulsante "Segna da rivedere" diventa "Non sono sicuro" (si usa prima di "Verifica", poi si disattiva). All'esame la domanda segnata vale come non sicura, coerente con il metodo dei tre giri ("se hai un'ipotesi, rispondi e segna"). Una risposta giusta ma non sicura mette la domanda nel ripasso con un passo già fatto: esce dopo 1 risposta giusta e sicura in un altro giorno.

## 3. Non obiettivi
- Nessun cambiamento al punteggio stimato, a `saa_topic` e alla composizione per dominio (20/17/15/13).
- Nessun algoritmo SM-2 con intervalli crescenti: con meno di un mese all'esame bastano due ripassi in giorni diversi.

## 4. Dati
Chiave nuova `saa_q = {id: {n, c, f, r, d}}`:

| Campo | Significato |
|---|---|
| n | risposte date |
| c | risposte giuste |
| f | 1 se la prima risposta era giusta |
| r | risposte giuste e sicure, in giorni diversi, da quando la domanda è entrata nel ripasso |
| d | giorno locale (`YYYY-MM-DD`) dell'ultimo passo di ripasso, `""` se nessuno |

- `saa_q` è in `PDEF`: si esporta, si importa e va nel gist (spec 009 e 016). `format` resta `1`: un file senza `saa_q` (esportato prima di questa spec) è valido e azzera `saa_q`; un'app vecchia ignora la chiave in più.
- `parseProg()` valida `saa_q` (contatori interi, `c ≤ n`, `f` 0/1, `d` stringa) e il campo opzionale `u = [c, n]` dello storico.
- Le domande già in `saa_wrong` da prima di questa spec non hanno stato: valgono come già viste (non contano tra le "nuove") e partono da `r = 0`.

## 5. Criteri di accettazione
- [x] Nuovo `tests/study_test.py` (360 px, tema chiaro e scuro): l'esame sceglie solo domande non viste quando ce ne sono abbastanza; testo di copertura in home; "Non sono sicuro" alto almeno 44 px e disattivato dopo "Verifica"; risposta giusta non sicura → nel ripasso con `r = 1`; risposta sbagliata → `r = 0`; ripasso nello stesso giorno non fa uscire nessuna domanda, quello del giorno dopo sì; punteggio "mai viste prima" nel risultato e `u` nello storico; nessuno scroll orizzontale.
- [x] `migration_test.py` aggiornato: dopo la prima risposta giusta la domanda resta nel ripasso, dopo la seconda in un altro giorno esce.
- [x] `progress_test.py` aggiornato: `saa_q` esportato e importato; file senza `saa_q` accettato; `saa_q` non valido rifiutato.
- [x] Smoke, PWA, exam e sync test → OK.
