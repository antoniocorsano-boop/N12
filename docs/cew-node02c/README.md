# CEW-NODE-02C — Ripristino del visualizzatore originale, TAV-02S

- **Traguardo:** eseguire il vero `build_viewer` CEW B1.2 sul sottografo pilastri 31/32/33 della TAV-02S; non costruire un altro viewer.
- **Originale del visualizzatore:** `checkpoint/cew-professional-document-workbench-v1-94f26d3`, file `scripts/cew_drawing_viewer.py`, Git blob `b9ffd46fdf6a9e57c91d5df9ef1b0b461733feaa`.
- **Sorgente primaria:** `archive/originali-alta-risoluzione`, commit `78c20a52db4f391ce0d13b9705b9f04737e218c9`, PDF `archive/documentazione_originaria/tavola2-2.pdf`, SHA-256 `cd03839589e60ee46b3fd398d6a9fabca1a446859e6693a47d0f83d0e930520f`; blob SHA `f29554feb301886888e018c51b163f3ee72f4bac`.
- **Verifica dei byte del PDF:** recuperato tramite connettore GitHub dal commit immutabile e verificato SHA-256 con implementazione SHA-256 sottoposta a prova su vettore noto (2026-12-04). Una pagina, `/MediaBox [0 0 1683.72000 3099.24000]`.
- **Immagine derivata:** archivio locale CEW-CAL-01 `TAV-02S-primary-300dpi.png`, 7016×12914 px, SHA-256 PNG `3859ec89efdf40d6b3d1279d3509784849bb47f7c949a6a8113835e6586d642f`. La registrazione è **transitoria, di sola lettura, valida esclusivamente come ausilio di revisione**, non modifica i registri canonici.
- **Codice:** `host_runtime.py` usa i moduli originali esattamente ripristinati sotto `experiments/cew_node02c/legacy/scripts` e il connettore `viewer_bridge.py` già qualificato. Il percorso `/drawings/TAV-02S` mantiene l'SVG e le funzioni originarie di zoom, panoramica, rotazione ed evidenze. I marcatori indicano tacche documentali, non il centro dei pilastri.
- **Servizio locale:** `host_server.py` serve l'HTML del **vero visualizzatore** e il PNG 300 dpi verificato (ridotto solo per visualizzazione); originale PDF restituito esclusivamente se localmente disponibile e con SHA corretto. In assenza di PDF locale l'accesso diretto restituisce 503 documentato, non un falso PDF.

## Avvio locale

Dalla radice del repository, con le dipendenze `Pillow` e gli strumenti di lettura già presenti, impostare `CEW_TAV02S_RASTER_ZIP` con il percorso al pacchetto qualificato e avviare:

```bash
python -m experiments.cew_node02c.host_server
```

L'eventuale `CEW_TAV02S_PDF` deve puntare al PDF **originale**; integrità verificata prima di servire qualsiasi byte.

## Blocchi distinti

1. Test locali del sottosistema e del vincolo sulle fonti ≠ prova end-to-end con l'intero visualizzatore storico: l'integrazione reale deve chiamare il codice originale recuperato, oltre a passare il relativo collaudo nel navigatore.
2. Nessuna coordinata globale XYZ; nessuna promozione metrica e nessuna autorizzazione M0-G.
3. I registri storici sono ripristinati **come copia isolata**. La Page transitoria TAV-02S non viene scritta nel registro canonico storico.