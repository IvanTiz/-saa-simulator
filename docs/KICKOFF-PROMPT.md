# Prompt di avvio per Claude Code

Apri la cartella del progetto nel terminale, lancia `claude` e incolla uno dei prompt qui sotto.

## 1. Primo avvio (orientamento, senza modifiche)
```
Leggi CLAUDE.md, docs/SPEC.md e docs/QUESTION-GUIDE.md. Avvia il server locale,
esegui tools/validate.py e tests/smoke_test.py e dimmi lo stato del progetto.
Poi proponimi un piano per la Fase 1 del backlog. Non modificare ancora nessun file.
```

## 2. Riequilibrare le opzioni (Fase 1, primo task)
```
Per ogni domanda segnalata da tools/validate.py con "correct option is much longer",
riscrivi le opzioni in modo che abbiano lunghezze simili: accorcia la corretta,
rendi i distrattori più specifici. Non cambiare quale risposta è corretta né il
significato; segui docs/QUESTION-GUIDE.md. Lavora a blocchi di 15 domande e
mostrami il diff di ogni blocco prima di andare avanti.
```

## 3. ID stabili
```
Migra public/bank.json da array posizionali a oggetti con id stabile
(q-0001…), come da docs/SPEC.md §6. Aggiorna index.html, tools/validate.py
e la migrazione di localStorage (saa_wrong da indici a id), senza perdere
i progressi esistenti. Aggiungi un test che verifichi la migrazione.
```

## 4. Nuove domande su un argomento
```
Aggiungi 10 domande sull'argomento "iac" seguendo docs/QUESTION-GUIDE.md.
Verifica ogni fatto sulla documentazione ufficiale AWS e mettimi l'URL nella
spiegazione. Applica la regola dei 3 mesi di CLAUDE.md. Poi esegui validate e smoke test.
```

## 5. PWA offline
```
Trasforma l'app in una PWA installabile e utilizzabile offline (manifest,
service worker che mette in cache index.html, bank.json e topics.json).
Nessuna dipendenza esterna. Verifica con lo smoke test.
```
