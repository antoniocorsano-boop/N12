# CEW-NODE-02D — Recupero qualificazione HTTP e preflight fiduciario storico

Data: 4 dicembre 2026 · Repository `antoniocorsano-boop/N12` · PR #187 in bozza.

## Due condizioni distintamente accertate

1. **Visualizzatore:** la funzione `build_viewer` del visualizzatore CEW storico era già stata recuperata byte-per-byte, e il grafo documentale 31–32–33 collegato all'SVG originale con TAV-02S. Il collaudo del navigatore precedente usava però un SourceWorkspace locale di prova, non i registri completi storici. Restava quindi scorretto dichiarare accettato il prodotto integrato.
2. **Qualificazione remota:** il job `targeted-intersource-human-review` della run GitHub `47392800145`, job `145250372239`, è fallito al download dell'artefatto hard-coded `13168600387` (HTTP 404). Le run precedenti del commit fissato `ebac21fc2cc49bff75e0cc7656ee30d219d44f14` (`41496709806`, `41496709844`) hanno attualmente zero artefatti elencati. Il calcolo ingegneristico non viene raggiunto: nessuna evidenza che l'algoritmo sia difettoso. **Non sostituire senza confronto di manifesti/digest** con un artefatto recente; non rilanciare la CI fino alla ricostruzione verificata della dipendenza.

## Lavorazione eseguita

- Nuovo controllo `experiments/cew_node02d/legacy_workspace_integrity.py` che riconosce **9 file storici** tramite Git blob SHA esatti, rispettando il checkpoint `94f26d36b4b3fa6f97891950e0f0bb05d9c2158d`. Qualsiasi file assente, alterato, collegamento simbolico o percorso insicuro blocca l'avvio.
- Collegamento del controllo al `main()` del servizio `experiments/cew_node02c/host_server.py` **prima** dell'esposizione HTTP. Nessun nuovo motore o duplicazione di visualizzatore.
- Integrazione HTTP locale sul contenuto generato dal vero `build_viewer` (con la sola fixture di mappe preesistente): pagina originale, `303` di navigazione, raster SHA-256 esatto a 90 dpi, route provenienza, PDF primario non disponibile `503`, DPI e tavole non ammesse `400/404`, nessuna scrittura canonica.
- Prove: 18 eseguite, 17 PASS e 1 SKIP esplicito perché il vero SourceWorkspace storico non è disponibile nel contenitore locale. La prova causale sul vero `host_server.main()` blocca l’avvio in assenza dei registri; il controllo dei nove file è qualificabile come PASS soltanto nell’ambiente che li materializza integralmente.

## Conclusione non promossa

`LOCAL_HTTP_EXACT_VIEWER_CONTRACT_PASS`, `HISTORICAL_WORKSPACE_COMPLETE_ACCEPTANCE=HOLD`, `SOURCE_PRIMARY_PDF_ROUTE=HOLD`, `ANDROID=NOT_TESTED`, `M0_G=HOLD`. Nessuna alterazione dei registri canonici, nessuna identità inter-tavola promossa e **zero XYZ certificati**.

## Unica chiusura richiesta

Riprodurre in ambiente isolato il candidato N12 corrente includendo tutti i nove file originali con le impronte del presente controllo; eseguire il vero SourceWorkspace e il servizio HTML+PNG+PDF, rendendo realmente disponibile il PDF originale verificato. Soltanto dopo il PASS dell'ambiente originale procedere a collaudo dispositivo reale; la run remota intersorgente rimane sospesa fino al recupero dell'artefatto predecessore esatto o di un sostituto dimostrato equivalente.