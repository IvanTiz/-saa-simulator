# Quickstart — verificare la spec 024

```bash
python3 tools/classify.py                  # distribuzione: nessuna domanda senza kind/qual
python3 tools/validate.py                  # OK, zero WARN; stampa le distribuzioni per kind, qual, formato, dominio
python3 tools/compare_bank.py main         # OK: domande esistenti con id, risposte, dominio e argomento invariati
python3 tools/check_refs.py                # OK (rete)
python3 tools/lesson_stamp.py              # 0 mini-lezioni da rileggere
python3 tools/originality.py "exam prep 11/exam prep 11"   # solo sul PC con i set: tutte le domande nuove passano
python3 tools/td_report.py "exam prep 11/exam prep 11"     # rigenera i numeri del report
```

Atteso dopo il blocco 1 (research R9): ~706 domande; risposte multiple ≥ 12% con ≥ 5 "Choose three"; `config` ≥ 5,5%; `migration` ≥ 12%; domini entro ±2 punti da 30/26/24/20; lacune ad alta priorità chiuse nel report.

## Test (server avviato)

```bash
python3 tests/types_test.py     # nuovo
# + tutti i test esistenti (smoke … glossary)
```

`types_test.py` (360 px, chiaro e scuro):
- Pratica con `#pKind` = config → tutte le domande hanno `kind` config (riconosciute dal testo in bank.json); combinazione con un argomento.
- Dopo "Verifica" il tag del tipo e del qualificatore è visibile; durante uno Sprint non lo è; compare nella revisione.
- Una "Choose three": "Scegli 3 risposte", "Selezionate n/3", Verifica abilitata solo a 3, mini-lezione con 3 righe "Perché non le altre", in esame parzialmente giusta = sbagliata.
- Home con `saa_q` seminato (≥ 5 risposte su due tipi, uno sotto il 70%) → barre per tipo, il tipo debole in rosso con "Pratica su questo tipo" che avvia la pratica filtrata.
- Esporta/importa progressi invariati (nessuna chiave nuova).
- Target ≥ 44 px, `scrollWidth ≤ 360`.

## Prova a mano
Pratica filtrata su "Migrazione e ibrido" dal telefono; una "Choose three" in pratica; sezione "Tipi di domanda" in home dopo qualche sessione.
