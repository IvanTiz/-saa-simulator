# Quickstart — Spec 027

## Prerequisiti

- Server avviato: `python3 -m http.server 8791 --directory public`.
- Su Windows, Playwright installato in `.venv`.

## Dati

```bash
python3 tools/validate.py            # OK, senza WARN
python3 tools/study_check.py --index # rigenera study/index.json dai file presenti
python3 tools/study_stamp.py         # 0 spiegazioni da rileggere
python3 tools/patterns.py --propose  # proposte di pattern per le domande senza pat
python3 tools/compare_bank.py main   # invariate le domande non cancellate (solo testo dei distrattori cambiato)
python3 tools/check_refs.py          # refs di domande, learn.json e study/*.json (serve la rete)
python3 tools/originality.py "exam prep 11/exam prep 11"   # 6 domande sostitutive (solo in locale)
python3 tools/lesson_stamp.py        # 0 mini-lezioni da rileggere
```

### Cosa deve stampare `validate.py`

- `study: N/7xx`, con il dettaglio per argomento.
- `pattern: N/7xx`.
- Nessuna riga `ERROR`/`WARN` sul fuori scope.

### Prove negative (su una copia dei dati)

- Mettere "AWS CDK" in un'opzione giusta → `ERROR`; in un distrattore → `WARN`.
- Togliere `an.no` da una spiegazione → `ERROR`.
- Aggiungere `"flash": []` → `ERROR`.
- Mettere in `pat` un id inesistente → `ERROR`.
- Cambiare il testo di una domanda con spiegazione → `study_stamp.py` la elenca da rileggere.

Formati e regole: vedi [data-model.md](data-model.md) e [research.md](research.md).

## App

```bash
python3 tests/study_expl_test.py   # nuovo
python3 tests/pwa_test.py          # study/index.json in SHELL, VERSION saa-v8
```

`study_expl_test.py` gira a 360 px, nei temi chiaro e scuro, con il tocco.

1. **Classificazione e pattern.** Su una domanda con `pat`, dopo "Verifica" compare la riga `Dominio N · Pilastro · Task`. Il chip del pattern è alto almeno 44 px e apre la scheda giusta.
2. **Risposta sbagliata, opzioni mescolate.**
   - Su una domanda con spiegazione, si risponde sbagliato e si apre "Spiegazione di studio".
   - Il verdetto cita le lettere mostrate nella sessione.
   - La 3.8 è aperta sull'opzione scelta.
   - I segnaposto corrispondono alle lettere della sessione: il testo della 3.7 per l'opzione sbagliata sta accanto alla sua lettera.
3. **Risposta giusta.** Il verdetto è "risposta corretta" e la 3.8 è chiusa.
4. **Risposta multipla.** Su una domanda "Choose two" con spiegazione, il verdetto elenca le scelte giuste e quelle sbagliate.
5. **Layout.** A 360 px `scrollWidth` resta ≤ 360 con tutte le sezioni aperte, e ogni `summary`, chip e link è alto almeno 44 px.
6. **Offline.**
   - Una spiegazione aperta online si riapre offline.
   - Una mai aperta mostra "Spiegazione non disponibile offline…".
7. **Senza spiegazione.** Su una domanda senza spiegazione non c'è il pulsante e la mini-lezione resta.
8. **Esame.** Durante un esame in corso il pulsante non è raggiungibile; dopo la consegna, nella revisione, sì.
9. **Domande cancellate.** Con `saa_wrong`, `saa_q` e un esame salvato che contengono `q-0518`, l'app si avvia senza errori di pagina. Il ripasso non propone `q-0518` e l'esame salvato non viene ripreso.

## Prima di consegnare

Si esegue tutta la suite di `CLAUDE.md`, più `study_expl_test.py`.

Prova a mano dal telefono: tre spiegazioni (una giusta, una sbagliata, una multipla) nei temi chiaro e scuro.
