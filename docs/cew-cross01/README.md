# CEW-CROSS-01 — Motore degli incroci tra assi e catene

## Componenti riutilizzabili

Il **nucleo geometrico** (`_line_intersection`) lavora su rette in coordinate 2D:
calcola l'intersezione tra l'asse prolungato e una catena di quota **finita**;
impone quasi ortogonalità (coseno angolare ≥ 0,95), appartenenza alla catena,
e successivamente l'aggancio a una tacca entro una tolleranza esplicita.
Non usa OCR, immagini o basi dati storiche.

L'**adattatore CEW-CAL-01** applica i contratti delle cinque quote già revisionate:
identità della tavola e impronte pixel congelate, numeri dei pilastri, tacche
originali, ricevute di lettura e conservazione delle esclusioni per balcone
(1,50 m) e trave emergente (70, unità da confermare). Il codice restituisce
uno stato **PENDING** quando mancano osservazioni geometriche autentiche.
Non inventa centri dei pilastri né li ricava dal solo numero di quota.

Il **selettore di strumenti** (`workflow_router.py`) sceglie la funzione coerente
con la fase. Le altre fasi rimandano agli strumenti già qualificati del progetto
senza aggirare i rispettivi contratti; l'esecuzione automatica del motore
avviene solo quando l'ingresso è completo.

| Fase | Componente esistente o nuovo |
| --- | --- |
| Rilevamento tacche | `structural_grid_endpoint_binding` |
| Lettura/identificazione pilastri | `column_axis_binding` |
| Proiezione assi e incroci | **`crossing_engine`**, nuovo |
| Revisione delle identità | `professional_axis_review` |
| Coerenza rete documentale | `independent_axis_qualification` |
| OCR | Dipendenza esterna già esistente in `anchor_discovery`, non incorporata nel pacchetto |

## Esecuzione locale, senza rete

Dal percorso contenente `experiments/`, `governance/` e `tests/`:

```bash
python -m unittest discover -s tests -p 'test_crossing_engine.py' -v
python -m experiments.cew_cal01.crossing_engine \
  --input governance/cew-cal01/CEW_CROSS01_INPUT_v1.json \
  --output CEW_CROSS01_REPLAY_v1.json \
  --source-root /percorso/raster_originali
```

Il secondo comando verifica prima i digest dei raster congelati se viene
passato `--source-root`; la verifica dei pixel richiede OpenCV, mentre i calcoli
geometrici e i test contrattuali utilizzano soltanto la libreria standard.

Utilizzo a fasi da un agente capace di eseguire processi locali:

```bash
python -m experiments.cew_cal01.workflow_router \
  --request richiesta_fase.json --output esito_fase.json
```

Esempio `richiesta_fase.json`: `{"stage":"AXIS_CHAIN_CROSSING","source_evidence":{...}}`.
La `source_evidence` è l'oggetto completo del file di ingresso. Senza evidenza,
lo strumento richiede i prerequisiti e non inventa il risultato.

## Qualificazione attuale, 4 dicembre 2026

- **SG-T01-02, 2,00 m**, pilastri 8–4: assi originali prolungati fino alla
  medesima linea di quota, aggancio delle due tacche **PASS**.
- Gli altri quattro interassi: **PENDING** perché le coordinate dei centri
dei pilastri e le direzioni rispetto alle catene non sono ancora attestate
nell'interfaccia di ingresso del nuovo motore. I numeri delle coppie sono
presenti nei documenti, ma non costituiscono da soli l'evidenza geometrica.
- Rilettura professionale: il fascicolo precedente rimane PENDING; una
  conferma della corretta visualizzazione non equivale a firma ingegneristica.
- Calibrazione, scrittura canonica, equivalenza fra tavole e autorità
  strutturale: **tutte vietate**.

Il motore non modifica il repository esistente o la rappresentazione canonica.