# Report — Spec 024: tipi di domanda, confronto tra fonti e lacune

Solo numeri aggregati e nomi di concetti: nessun testo dei set Tutorials Dojo (TD) o della Study Guide.
Classificazione con le regole di `tools/kinds.py`, applicate allo stesso modo a tutte le fonti (TD: testo della domanda fino al "?" o a "(Select …)").

## Banca prima del blocco (626 domande, classificazione rivista)

Proposta automatica (`classify.py --propose`) + revisione manuale: 17 avvisi di qualificatore risolti (regole estese: "reduces cost the MOST", "MOST improve", "MOST manageable", "LEAST custom code", "least disruption"; "MOST likely cause/fix" non è un qualificatore), 29 domande con più segnali decise a mano (12 cambiate), regola del troubleshooting ristretta ai malfunzionamenti osservati (83 domande riportate a servizio/qualificatore/migrazione). `validate.py` → OK, 0 WARN.

| Tipo | Banca | TD (479) |
|---|---|---|
| Scelta del servizio | 60,5% | 54,3% |
| Architettura con qualificatore | 15,3% | 20,5% |
| Migrazione e ibrido | 8,6% | 13,6% |
| Troubleshooting | 4,2% | 5,8% |
| Policy e configurazioni | 6,4% | 3,8% |
| Concetto e principio | 5,0% | 2,1% |

| Qualificatore | Banca | TD |
|---|---|---|
| MOST cost-effective | 7,3% | 6,9% |
| LEAST operational overhead | 3,5% | 6,5% |
| MOST secure | 1,3% | 1,7% |
| Highly available | 1,8% | 7,7% |
| Best performance | 2,1% | 1,3% |
| Fastest / least effort | 2,4% | 2,5% |
| nessuno | 81,6% | 73,5% |

| Formato | Banca | TD |
|---|---|---|
| Scelta singola | 90,9% | 85,8% |
| Choose two | 9,1% | 13,8% |
| Choose three | 0% | 0,4% |

Domini della banca: 30,7 / 25,1 / 24,9 / 19,3%.

## Obiettivi del blocco (aggiornati con le regole definitive)

SC-005 è già rispettato (nessun tipo sotto la metà della quota TD). Obiettivi di calibrazione: migrazione ≥ 10%, qualificatore ≥ 17%, "highly available" ≥ 4%, LEAST operational overhead ≥ 5%, risposte multiple ≥ 12% con ≥ 5 Choose three, domini 30/26/24/20 ± 2.
