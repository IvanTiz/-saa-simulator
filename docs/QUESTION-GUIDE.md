# Guida alla scrittura delle domande

Le domande devono assomigliare a quelle dell'esame SAA-C03 e insegnare qualcosa anche quando si sbaglia.

## Stile esame
- **Scenario, non definizione.** Un'azienda, un vincolo, una richiesta: "A company runs… must… Which solution meets these requirements?"
- **Qualificatori espliciti** quando servono: *MOST cost-effective*, *LEAST operational overhead*, *MOST secure*, *highest availability*. Sono loro a decidere tra due risposte tecnicamente valide.
- **Una sola risposta difendibile.** Se due opzioni sono entrambe corrette, aggiungi un vincolo allo scenario.
- **Distrattori reali:** ogni opzione sbagliata è un servizio o una configurazione **che esiste**, usata nel posto sbagliato (es. Vault Lock in governance invece che compliance, AWS RAM per condividere tra Region). Mai funzionalità inventate.
- **Opzioni di lunghezza e tono simili.** La giusta non deve essere la più lunga, la più precisa o l'unica con il nome del servizio completo.
- **Niente indizi nel testo** (non scrivere "gateway endpoints cannot be used from on premises" se la domanda chiede proprio questo).
- **"Choose two":** 5 opzioni, 2 corrette, testo che termina con "(Choose two.)".
- **Lingua:** inglese, nomi ufficiali dei servizi ("Amazon S3 Glacier Deep Archive", "AWS IAM Identity Center").

## Campi della domanda
- `id`: per una domanda nuova usa il prossimo id libero (lo stampa `python3 tools/validate.py`, es. `q-0261`). Non cambiare mai l'id di una domanda esistente e non riusare l'id di una domanda cancellata.
- `updated`: data di oggi (`YYYY-MM-DD`) quando crei la domanda o ne cambi il significato (testo, opzioni, risposta, spiegazione).
- `refs`: gli URL della documentazione ufficiale AWS usati per verificare i fatti della domanda.
- Formato completo in `docs/SPEC.md` §4.

## Spiegazione (campo `explanation`)
1. Perché la risposta corretta soddisfa i requisiti, citando il vincolo decisivo.
2. Perché ciascuna alternativa non va (una frase per distrattore).
3. Se un valore è cambiato di recente: nota finale con data e fonte, applicando la regola dei 3 mesi.

## Verifica dei fatti
- Fonte ufficiale per ogni numero o limite (docs.aws.amazon.com, pagine prodotto e prezzi aws.amazon.com, What's New).
- Controlla che il servizio non sia dismesso o chiuso ai nuovi clienti.
- Esegui `python3 tools/validate.py` e risolvi errori e nuovi WARN.

## Esempio buono
> A company must copy 200 TB from an on-premises NFS share to Amazon S3 over its 10 Gbps Direct Connect link, with scheduling, integrity checks and minimal scripting. What should be used?
> A. AWS DataSync · B. A custom rsync script on EC2 · C. AWS Storage Gateway Tape Gateway · D. S3 Transfer Acceleration

Scenario concreto, vincoli che escludono le alternative, opzioni brevi e tutte reali.
