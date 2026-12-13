# Crediti e licenze

Questo simulatore contiene materiale **adattato** dal repository open source
[ChathurangaVKD/AWS-Certified-Solutions-Architect-Associate-SAA-C03](https://github.com/ChathurangaVKD/AWS-Certified-Solutions-Architect-Associate-SAA-C03),
commit `85e7e15bc387468a1c77376dbf6541007c214603` (2026-12-07), distribuito con licenza MIT (testo completo sotto).

## Cosa è derivato (spec 025)
- **Domande**: nuove domande d'esame (id `q-09xx`, campo `origin: "mit-saa-c03"`) sui concetti che le domande del repository coprivano e la banca no; riscritte in stile d'esame e verificate sulla documentazione AWS.
- **Schemi**: gli schemi dell'atlante per EBS, file system, monitoraggio, IaC, container e costi, ispirati ai diagrammi Mermaid del repository e ridisegnati.
- **Pattern d'esame**: la sotto-scheda "Pattern" del glossario, ricavata dal master sheet dei pattern architetturali.
- **Laboratori** e **metodo di studio**: i laboratori interattivi (ispirati ai playbook) e il percorso, la routine e la checklist pre-esame del pannello "Pronto all'esame?" (ispirati allo STUDY-ROADMAP).

Non sono stati usati: `exam-reviews/` (log personali), il PDF della exam guide incluso nel repository, le note "fast learn".
Ogni fatto è stato ricontrollato sulla documentazione AWS ufficiale; eventuali errori sono di questo progetto, non del repository originale.

## Diagrammi dei pattern d'esame (spec 027)
Le immagini in `public/diagrams/` (una per pattern) sono disegnate per questo progetto con la libreria Python
[diagrams](https://github.com/mingrammer/diagrams) (licenza MIT, usata solo per generarle con `tools/pattern_diagrams.py`)
e contengono le **AWS Architecture Icons** che la libreria include. AWS permette a clienti e partner di usare queste icone
"to create architecture diagrams" (https://aws.amazon.com/architecture/icons/). Le icone restano di AWS; i nomi
dei servizi sono marchi di Amazon.com, Inc. o delle sue affiliate. Il simulatore non è affiliato ad AWS.

## Licenza del repository originale

```
MIT License

Copyright (c) 2025 AWS Solution Architect Study Guide Contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

```
