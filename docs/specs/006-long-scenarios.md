# Spec 006 — Domande in stile scenario lungo

| Voce | Valore |
|---|---|
| Stato | Completata (branch `feature/long-scenarios`) |
| Data | 2026-12-05 |
| Dipende da | spec 002 (regole di lunghezza), spec 003 (`refs`), spec 005 (350 domande) |

## 1. Problema
Le domande dell'esame vero sono scenari: un'azienda, un contesto, vincoli che si contraddicono e una richiesta precisa. Le nostre sono quasi definizioni.

| Misura | Domande d'esempio ufficiali AWS (SAA-C03, 20 domande) | Banca (350) |
|---|---|---|
| Parole per testo (media) | circa 64 | 26 |
| Testi con almeno 50 parole | la maggior parte | 0% |

Così ci si allena a riconoscere il servizio dalla parola chiave, non a leggere uno scenario e scartare le opzioni.

## 2. Obiettivi
1. Testi di 50–90 parole: azienda e contesto, situazione attuale o problema, 2–3 requisiti o vincoli, domanda finale con un qualificatore quando serve (*LEAST operational overhead*, *MOST cost-effective*, *MOST secure*).
2. Opzioni come frasi complete e d'azione ("Create…", "Configure…", "Migrate…"), tutte plausibili, nel rispetto delle regole R1–R4.
3. Media della banca ≥ 55 parole per testo alla fine della spec.

## 3. Non obiettivi e regole
- **Fonti**: come modello di stile si usano solo le domande d'esempio ufficiali AWS e la guida d'esame. **Mai** domande da siti di "dump" (ExamTopics e simili): sono domande d'esame trapelate, vietate dal regolamento delle certificazioni AWS e coperte da copyright.
- Non cambia il concetto verificato, né la risposta giusta, né `id`, `domain` o `topic`. `compare_bank.py` lo controlla.
- Ogni fatto nuovo inserito nello scenario (numeri, comportamenti) va verificato come sempre; `refs` aggiornati se servono.
- La spiegazione resta breve: perché la giusta soddisfa il vincolo decisivo e perché le altre no.

## 4. Metodo
1. Blocchi di circa 35 domande, per argomento.
2. Per ogni domanda: scenario riscritto, opzioni riscritte, spiegazione aggiornata se le opzioni cambiano, `updated` alla data del blocco.
3. Controlli: `validate.py` (zero WARN, R3 nel 15–30%), `compare_bank.py main`, `check_refs.py`, smoke e migration test. `validate.py` stampa la media delle parole per testo e la quota sopra le 50.
4. Interfaccia: verificare a 360 px che testi e opzioni più lunghi restino leggibili (smoke test).

## 5. Blocchi
| Blocco | Contenuto | Stato |
|---|---|---|
| 0 | 10 domande campione (q-0001, 0009, 0012, 0018, 0027, 0031, 0038, 0055, 0063, 0104): 63–71 parole ciascuna | fatto, stile approvato |
| 1 | s3: 32 domande, 50–72 parole | fatto |
| 2 | msg: 32 domande, 50–68 parole | fatto |
| 3 | db e ddb: 37 domande, 48–70 parole | fatto |
| 4 | ec2 ed edge: 41 domande, 48–70 parole | fatto |
| 5 | sec e iam: 36 domande, 48–70 parole | fatto |
| 6 | elb, conn e cost: 40 domande, 49–68 parole | fatto |
| 7 | wa, mon, files ed ebs: 48 domande, 50–70 parole | fatto |
| 8 | iac, dr, cont, data, sgnacl, vpc, infra (74 domande) e frase di contesto aggiunta alle 66 domande ancora sotto le 50 parole | fatto |

## 6. Note di implementazione
- `validate.py` stampa la riga `scenario:` con la media delle parole per testo e quante domande hanno almeno 50 parole (dopo il blocco 0: media 28, 10/350).
- Blocco 0: risposte, `id`, dominio e argomento invariati (`compare_bank.py`); un URL aggiunto (`refs`) per q-0012 (GuardDuty ed EventBridge) e q-0055 (upload di oggetti S3), entrambi verificati.
- Prova a 360 px nei due temi con una domanda da 67 parole: testo e opzioni leggibili, nessuno scroll orizzontale.
- `compare_bank.py` segnala "updated not changed" per 7 domande: erano già state modificate oggi (spec 002), quindi la data è la stessa. Avviso innocuo.
- Risultato finale: 350/350 domande con almeno 50 parole; media 56, mediana 55,5, minimo 50, massimo 72 (domande d'esempio ufficiali: circa 64). Prima della spec: media 26, nessuna sopra le 50.
- Risposte, `id`, dominio e argomento invariati per tutte le 350 domande (`compare_bank.py main`: 350 modificate, 0 errori). Regole di lunghezza: 0 WARN, giusta più lunga nel 27%.
- Nei blocchi 1–8 le opzioni sono state riscritte solo dove erano definizioni brevi; dove erano già frasi d'azione equilibrate sono rimaste, per non alterare l'equilibrio R1–R4.
- Le frasi di contesto aggiunte nell'ultimo passaggio non introducono fatti tecnici: descrivono l'azienda o la situazione. Le ripetizioni "A company… A company…" create dall'aggiunta sono state corrette in "The company" (31 domande).
- Rilettura a campione di 5 domande casuali: testi coerenti, risposta giusta sempre sostenuta dallo scenario.

