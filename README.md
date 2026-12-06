# Simulatore AWS SAA-C03

Simulatore d'esame per AWS Certified Solutions Architect – Associate: 528 domande in stile esame, esame completo da 65 domande in 130 minuti, pratica per dominio e argomento, ripasso degli errori, 22 schede di ripasso con diagrammi.

## Avvio rapido
```bash
python3 -m http.server 8791 --directory public
# apri http://localhost:8791
```

## Controlli
```bash
python3 tools/validate.py          # integrità e qualità della banca domande
python3 tools/compare_bank.py main # struttura delle domande invariata rispetto a main
python3 tools/check_refs.py        # gli URL in refs sono pagine reali (serve la rete)
python3 tests/smoke_test.py        # tocco su mobile, temi chiaro/scuro (richiede playwright)
python3 tests/migration_test.py    # migrazione dei progressi in localStorage (richiede playwright)
python3 tests/pwa_test.py          # manifest, service worker, uso offline (richiede playwright)
python3 tests/progress_test.py     # esporta/importa i progressi (richiede playwright)
python3 tests/exam_test.py         # modalità esame: revisione, ripresa, consegna (richiede playwright)
```

## Documenti
- `CLAUDE.md` — regole del progetto per Claude Code
- `docs/SPEC.md` — funzioni, modello dati, problemi noti, backlog
- `docs/QUESTION-GUIDE.md` — come scrivere e verificare le domande
- `docs/KICKOFF-PROMPT.md` — prompt pronti per iniziare con Claude Code
- `docs/specs/` — una spec per ogni sviluppo

## Uso offline e installazione
Dopo la prima apertura l'app funziona anche senza rete (service worker, spec 008). Dal telefono si può aggiungere alla schermata home: Chrome/Android "Installa app", Safari/iOS "Condividi → Aggiungi alla schermata Home". Serve un sito in HTTPS (o `localhost`).

## Spostare i progressi
Storico, errori e statistiche restano nel browser. Per passarli dal telefono al PC (o all'app installata) usa in home **Esporta progressi**, che scarica un file JSON, e sull'altro dispositivo **Importa progressi**: i dati presenti vengono sostituiti, dopo una conferma (spec 009).

## Pubblicazione
L'app è statica: basta pubblicare la cartella `public/` su qualsiasi hosting statico (S3 + CloudFront, Amplify Hosting, GitHub Pages).
