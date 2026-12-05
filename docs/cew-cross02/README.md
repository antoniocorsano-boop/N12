# CEW-CROSS-02 — Testimonianze grafiche degli assi e incroci sulle catene

Questa lavorazione estende il motore qualificato CEW-CROSS-01 senza riscriverne
il nucleo `_line_intersection`. La sorgente è costituita da raster originali
congelati TAV-01S e TAV-02S a 300 dpi.

## Procedura per un agente che utilizza gli strumenti

1. `TICK_DISCOVERY`: acquisire le tacche, la quota e la ricevuta della lettura.
2. `AXIS_IDENTIFICATION`: acquisire i pilastri numerati e la loro collocazione
   sulla tavola intera, non soltanto nel ritaglio.
3. `SOURCE_AXIS_WITNESS_ACQUISITION`: calcolare tratti d'asse dai pixel delle
   sezioni originali, eseguire le proiezioni e misurare gli scarti con le tacche.
4. `HUMAN_REVIEW`: mostrare le immagini con le quote e gli assi, raccogliere una
   decisione esplicita per ogni corrispondenza senza presumere una firma tecnica.
5. `CHAIN_COHERENCE`: verificare continuità e compatibilità documentale.

L'adattatore `source_axis_bridge` richiede in modo obbligatorio i due raster
originali: non accetta come prova sufficiente un risultato JSON precalcolato.
Il componente `source_axis_witness` usa finestre osservate sulle carpenterie
originarie e riconosce tratti d'asse con OpenCV o, nel caso di una linea
interrotta dalla trave, un tratto di prosecuzione effettivamente visibile.
Le finestre sono dichiarate nel codice e devono essere riqualificate prima
dell'applicazione ad altre tavole.

## Esecuzione

Dal percorso che contiene `experiments/`, `tests/` e `governance/`:

```bash
export CEW_CROSS02_SOURCE_ROOT=/percorso/raster_originali
python -m unittest discover -s tests/cew_cal01 -p 'test_*.py' -v
python -m experiments.cew_cal01.source_axis_bridge \
  --source-root "$CEW_CROSS02_SOURCE_ROOT" \
  --input governance/cew-cal01/CEW_CROSS01_INPUT_v1.json \
  --output CEW_CROSS02_REPLAY_v1.json
```

Il `workflow_router.route` accetta ora `stage=SOURCE_AXIS_WITNESS_ACQUISITION`
con `source_root` e `source_evidence`; senza entrambi restituisce
`EVIDENCE_REQUIRED`, senza tentare alcuna inferenza.

## Risultato sul banco di prova

Tutte e cinque le relazioni restituiscono una **corrispondenza di proiezione
geometrica entro una tolleranza esplicita di 10 pixel**, senza stima di scala:

- TAV-01S: pilastri 18–19, quota 4,05 m: scarti 7/6 px, prolungamento >3.000 px;
  **verifica prioritaria** a causa della proiezione lunga;
- TAV-01S: pilastri 8–4, quota 2,00 m: risultato invariato di CROSS-01;
- TAV-02S: pilastri 31–32, 6,25 m: scarti 4,5/2 px;
- TAV-02S: pilastri 32–33, 4,95 m: scarti 2/0 px;
- TAV-02S: pilastri 9–1, 5,60 m: scarti 3/2 px.

La qualificazione attuale è **solo geometrico-documentale**. Le linee di
proiezione sono approssimate orizzontali/verticali; la possibilità di errori
da scansione e l'ambiguità dei segni nelle tavole impongono riesame delle prove.

Sono proibiti: promozione automatica di ancore metriche, calibrazione globale,
scritture canoniche, equivalenza automatica tra tavole e autorizzazione
professionale o ingegneristica. La decisione professionale sui cinque casi
resta PENDING.