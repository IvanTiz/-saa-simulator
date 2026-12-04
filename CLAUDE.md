# CLAUDE.md — Simulatore AWS SAA-C03

Istruzioni per Claude Code su questo repository. Leggi anche `docs/SPEC.md` (cosa fa l'app) e `docs/QUESTION-GUIDE.md` (come si scrivono le domande).

## Cos'è
Simulatore d'esame per **AWS Certified Solutions Architect – Associate (SAA-C03)**, usato per lo studio personale e del team (esame previsto a fine dicembre 2026).
Oggi è una single-page app statica: un `index.html` con CSS e JS inline che carica due file JSON.

## Struttura
```
public/index.html    app (HTML + CSS + JS vanilla, nessuna dipendenza, nessun build)
public/bank.json     banca domande (260), formato in docs/SPEC.md
public/topics.json   22 argomenti: nome, pagine della dispensa, punti chiave, link alla doc AWS
tools/validate.py    validazione di bank.json e topics.json (va eseguito dopo ogni modifica ai dati)
tests/smoke_test.py  test Playwright su viewport mobile, tema chiaro e scuro
docs/                specifica, guida alle domande, prompt di avvio
```

## Comandi
```bash
python3 -m http.server 8791 --directory public     # avvio locale → http://localhost:8791
python3 tools/validate.py                          # deve stampare OK (i WARN vanno ridotti)
pip install playwright && python -m playwright install chromium   # una volta
python3 tests/smoke_test.py                        # con il server avviato
```
Non aprire `index.html` con `file://`: il `fetch()` dei JSON fallisce. Usa sempre il server.

## Regole del progetto
- **Lingua:** interfaccia (pulsanti, menu, messaggi) in **italiano**; domande, opzioni, spiegazioni, nomi degli argomenti, punti di ripasso ed etichette degli schemi in **inglese**, con i termini ufficiali AWS. L'utente studia in inglese per ritrovare le stesse parole all'esame.
- **Fonti:** ogni fatto (limiti, valori, comportamento dei servizi) va verificato sulla documentazione ufficiale AWS (docs.aws.amazon.com, aws.amazon.com). Mai inventare servizi, funzionalità o opzioni.
- **Regola dei 3 mesi:** le FAQ di AWS Certification dicono che una novità entra negli esami solo dopo 3 mesi di disponibilità generale. La risposta corretta usa i valori in vigore da almeno 3 mesi prima della data d'esame; le novità più recenti vanno solo nella spiegazione, come nota (esempio: timeout Lambda di 30 minuti dal 19/11/2026 → la risposta d'esame resta 15 minuti).
- **Servizi dismessi o chiusi ai nuovi clienti** (OpsWorks, QLDB, Data Pipeline, Snowball Edge, App Runner, Spot blocks…): mai come risposta corretta; ammessi come distrattori solo se ancora plausibili.
- **Dispensa del corso** (Architecting on AWS 7.12.9): è materiale protetto da copyright, non va mai copiata nel repository. Si citano solo modulo e pagine (`"m"` in topics.json).
- **Mobile first:** l'utente studia dal telefono (app Claude). Ogni modifica alla UI va provata con `tests/smoke_test.py` (tocco, temi chiaro e scuro). Target touch ≥ 44 px, nessuno scroll orizzontale a 360 px.
- **Colori:** le variabili CSS usano `light-dark()` con un blocco `@supports not` di fallback per i browser più vecchi (iOS non aggiornati). Non rimuovere il fallback: senza, la selezione delle risposte diventa invisibile.
- **Dati utente:** storico, errori e statistiche per argomento stanno in `localStorage` (chiavi `saa_hist`, `saa_wrong`, `saa_topic`), sempre dentro try/catch. Gli errori sono salvati come **indici** di bank.json: se riordini o cancelli domande, quegli indici puntano a domande diverse. Prima di farlo, migra a ID stabili (vedi backlog).

## Prima di consegnare una modifica
1. `python3 tools/validate.py` → OK, senza nuovi WARN.
2. `python3 tests/smoke_test.py` → OK.
3. Prova a mano: un esame completo (65 domande, timer, consegna) e il ripasso di un argomento.
