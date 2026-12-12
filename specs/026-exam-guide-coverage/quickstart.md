# Quickstart — Spec 026

Prerequisiti: server avviato (`python3 -m http.server 8791 --directory public`), Playwright in `.venv` su Windows.

## Dati

```bash
python3 tools/validate.py          # OK, senza WARN; righe "task 1.1: N" per i 14 task; nessun concetto o servizio sotto soglia
python3 tools/classify.py --tasks  # proposte di task per le domande senza task (0 a fine lavoro)
python3 tools/compare_bank.py main # id, risposte, dominio, argomento invariati sulle domande esistenti
python3 tools/check_refs.py        # refs nuovi (rete)
python3 tools/originality.py "exam prep 11/exam prep 11"   # domande nuove (solo in locale)
python3 tools/lesson_stamp.py      # 0 mini-lezioni da rileggere
```

Risultati attesi (vedi [data-model.md](data-model.md), [research.md](research.md) R3–R5):
- errore se una domanda non ha `task` o ha un task di un altro dominio (provare cambiando a mano un `task` in una copia);
- pesi dei domini entro ±2 da 30/26/24/20;
- ogni concetto di `guide.json` ≥ `min`, ogni servizio `active` ≥ 1 risposta giusta.

## App

```bash
python3 tests/tasks_test.py   # nuovo
```

`tasks_test.py` (360 px, tema chiaro e scuro, tocco):
1. il filtro `#pTask` ha 14 voci; scegliendo "4.4" `#pDom` diventa 4 e tutte le domande proposte hanno task 4.4;
2. dopo risposte simulate (`saa_q` precaricato), la sezione "Task della guida" mostra le righe con percentuali corrette e il pulsante `data-task` sul task più debole; toccarlo avvia la pratica su quel task;
3. con un esame in corso i pulsanti `data-task` non sono raggiungibili;
4. nessuno scroll orizzontale, controlli ≥ 44 px;
5. offline: `guide.json` servito dalla cache del service worker.

Poi tutti i test esistenti (`smoke`, `migration`, `pwa`, `progress`, `exam`, `sync`, `study`, `ready`, `flashcard`, `timing`, `lesson`, `glossary`, `types`) → OK; `pwa_test.py` aggiornato per `guide.json` in `SHELL` e `VERSION` `saa-v6`.

## A mano

Un esame completo (65 domande, timer, consegna) e una pratica su un task dal telefono.
