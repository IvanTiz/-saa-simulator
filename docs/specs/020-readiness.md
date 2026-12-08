# Spec 020 — Pannello "Pronto all'esame?"

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/readiness`) |
| Data | 2026-12-08 |
| Backlog | SPEC.md §6, Fase 2 |
| Dipende da | spec 018 (domande viste), spec 009 (esporta/importa), spec 016 (sincronizzazione) |

## 1. Problema
La home mostrava numeri sparsi (storico, argomenti deboli, copertura), ma non rispondeva alle due domande che contano a poche settimane dall'esame: "sono pronto?" e "cosa faccio oggi?".

## 2. Comportamento
Riquadro in cima alla home, sotto i numeri dell'esame.

**Data dell'esame.** Campo data con "Salva data"; poi il conto alla rovescia ("Esame tra 21 giorni", "Esame domani", "Esame oggi") con il giorno della settimana e "Cambia data". La data è nella chiave `saa_date` (`YYYY-MM-DD`, `""` se non impostata).

**Obiettivi di preparazione** (✓ raggiunto, ○ non ancora), con margine sulla soglia di 720 (≈ 69% di risposte giuste nella stima lineare):

| Obiettivo | Valore |
|---|---|
| Media degli ultimi 3 esami completi | ≥ 750 (servono almeno 3 esami) |
| Giuste al primo tentativo (spec 018) | ≥ 75% su almeno 100 domande viste |
| Banca vista | ≥ 80% |
| Argomenti sotto il 70% (con almeno 5 risposte) | nessuno |

Verdetto: "Sì: tutti gli obiettivi raggiunti" (verde) oppure "Non ancora: n/4 obiettivi" (rosso). Le soglie sono in `READY` in `app.js`.

**Oggi:**
- "Rispondi a N domande (prima le nuove)": le domande mai viste divise per i giorni che mancano meno 3 (gli ultimi sono per il ripasso), tra 20 e 80; senza data si contano 14 giorni. Il progresso somma le domande dei tentativi di oggi nello storico.
- "Ripassa gli errori in lista": quante restano da ripassare oggi (spec 018).
- "Un esame completo ogni 2–3 giorni": fatto oggi / ieri / n giorni fa.

**Ultimi giorni** (3 o meno all'esame): ripasso degli errori, rilettura di "Tips & tricks", niente argomenti nuovi.

## 3. Dati
- `saa_date` è in `PDEF`: si esporta, si importa e va nel gist. Un file senza `saa_date` resta valido (data vuota); una data in un altro formato viene rifiutata.
- Lo storico salva la data come `DD/MM HH:MM` senza anno: per oggi e per l'ultimo esame si usa la data più recente, fino a oggi, con quel giorno e mese. Nessun campo nuovo nello storico.

## 4. Non obiettivi
- Nessuna notifica o promemoria (servirebbe un server push).
- Nessuna previsione del punteggio reale: le soglie sono obiettivi di studio, non una garanzia.

## 5. Criteri di accettazione
- [x] Nuovo `tests/ready_test.py` (360 px, tema chiaro e scuro): data salvata in `saa_date`, conto alla rovescia, "Cambia data" con la data precompilata, obiettivo di domande calcolato dai giorni rimasti, piano "Ultimi giorni" a 2 giorni, verdetto "Sì" con uno stato pronto simulato, "fatto oggi" dopo un esame di oggi, pulsanti alti almeno 44 px, nessuno scroll orizzontale.
- [x] `progress_test.py` aggiornato: `saa_date` esportata e importata, file senza `saa_date` accettato, data non valida rifiutata.
- [x] Smoke, migration, PWA, exam, sync e study test → OK.
