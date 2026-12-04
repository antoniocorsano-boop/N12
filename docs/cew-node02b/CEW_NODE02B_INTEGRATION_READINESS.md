# CEW-NODE-02B — Reintegrazione del visualizzatore originale: verifica e contratto

Data: 2026-12-04 · Repository N12 · PR #187 in bozza.

## Diagnosi eseguita
1. Il candidato corrente `09388bb6efaf7d84b531c8c150d60f2afe93deb7` contiene il grafo NODE-01 e il prototipo NODE-02, ma **non** gli script di esercizio del visualizzatore professionale né i registri delle pagine: questo non è il prodotto grafico completo.
2. Nel ramo storico verificato `checkpoint/cew-professional-document-workbench-v1-94f26d3` esiste il vero visualizzatore CEW, **riusabile**: `scripts/cew_drawing_viewer.py` (Git blob `b9ffd46fdf6a9e57c91d5df9ef1b0b461733feaa`), con struttura `drawingSvg` e `pageGroup` e strumenti di zoom, pan, rotazione e overlay preesistenti. Si appoggia a `scripts/cew_source_evidence_workspace.py` (blob `dac501dc11bd1986ea67fe8ecc6c5388ee709d6b`), non deve essere riscritto.
3. L'indice storico documenta `TAV-02S`, PDF `archive/documentazione_originaria/tavola2-2.pdf`, SHA-256 `cd03839589e60ee46b3fd398d6a9fabca1a446859e6693a47d0f83d0e930520f` e origine archivio `78c20a52db4f391ce0d13b9705b9f04737e218c9`.
4. **Condizione mancante:** nel `CEW_PAGE_REGISTRY_v1.csv` storico è registrata la pagina TAV-05S, non quella TAV-02S. Quindi il visualizzatore originale non è ancora pronto per la tavola pilota: NON attribuire `Page READY` né coordinate sorgente→pagina senza averne verificato immagine, dimensioni e trasformazione.
5. Il grafo `CEW_NODE01_DOCUMENTARY_GRAPH_v1` contiene 9 identificativi, 5 interassi e relazione 31–32–33 documentata, con X/Y/Z globali `ND`. Non è consentito promuovere automaticamente elementi su tavole diverse.

## Intervento concreto
Nuovo adattatore **solo lettura** `experiments/cew_node02b/viewer_bridge.py`: accetta la funzione storica `build_viewer(source_id)` mediante `bind_legacy_builder` e arricchisce **il suo stesso SVG** con la selezione delle tacche documentali 31, 32, 33 e il pannello delle due relazioni. Non introduce un nuovo visualizzatore né altera le funzioni preesistenti, e respinge il contesto se:
- mancata identità del grafo o stato di autorità differente;
- PDF/raster con impronte incongruenti;
- pagina/transform non verificati READY;
- scala/anisotropia del raster non conforme;
- marcatori di struttura HTML del vero viewer non presenti;
- quote, coordinate o nodi 3D già promossi senza ricevuta;
- relazione o tacca condivisa diversa dai dati sorgente.

Le posizioni mostrate sono **tacche della catena di quota**, non centri dei pilastri, e la conversione raster→pagina serve alla visualizzazione. Non è calibrazione verso metri o calcolo strutturale.

## Prove e limite
- 13/13 prove locali dei contratti e dei fallimenti attesi.
- Due prove Chromium, 390/1200 px, sulla **struttura HTML campione che rispetta esattamente i punti d'inserimento dell'originale**, con selezione 31→33→32; immagine e SVG originali non sostituiti.
- **NON collaudato sul visualizzatore originale in esecuzione.** Il ramo corrente non include ancora la sua infrastruttura e la pagina TAV-02S non ha un `PageTransform READY` verificato. Nessuna integrazione produttiva dichiarata, nessun invito all'utente a installare un secondo programma.

## Prossimo intervento unitario, senza nuovi riconoscitori
Recuperare e verificare **la versione esatta** del precedente ambiente di visualizzazione, il suo punto di ingresso applicativo e i soli registri necessari, senza duplicare dati canonici. Ripristinare la sorgente originale di TAV-02S e validare Page + raster 300dpi + trasformazione; eseguire questo stesso adattatore nella **vera applicazione**, quindi test mobile e riapertura con le medesime revisioni. Se queste precondizioni non sono soddisfatte, stato `HOLD_SOURCE_VIEWER_RUNTIME_AND_PAGE_READY`, non `PASS`.