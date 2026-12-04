# CEW-NODE-02E — Recupero riproducibile dell'intero SourceWorkspace

**Data:** 2026-12-04. **Ramo:** `feat/cew-cal01-primary-metric-calibration`. **Obiettivo:** passare dal visualizzatore storico recuperato all'ambiente documentale originale con fonte primaria materializzata, senza alterare gli archivi canonici.

## Stato delle evidenze

- L'archivio della PR contiene già i nove file originali del visualizzatore storico e dei registri; i SHA Git blob sono fissati nel verificatore CEW-NODE-02D. Nel precedente laboratorio locale era presente una versione dimostrativa del modulo SourceWorkspace, non i nove file interi.
- Il PDF originale `TAV-02S`, in archivio al commit `78c20a52db4f391ce0d13b9705b9f04737e218c9`, corrisponde a SHA-256 `cd03839589e60ee46b3fd398d6a9fabca1a446859e6693a47d0f83d0e930520f`; dimensioni 660309 B, pagina unica 1683,72 × 3099,24 pt. Controlli acquisiti nelle lavorazioni precedenti.
- **Nuova lavorazione effettiva:** modulo `experiments/cew_node02e/source_materialization.py` che (a) riqualifica i nove file del checkout, (b) li conserva in un'area isolata verificata alla chiusura dell'accesso, (c) acquisisce *soltanto su comando esplicito* il PDF dal commit immutabile, (d) verifica dimensioni, firma PDF, SHA-256, numero di pagine e rettangolo geometrico, (e) deposita la fonte in cache mediante collegamento esclusivo senza sovrascrivere file esistenti, (f) esegue il preflight con raster SHA verificato senza promuovere XYZ né scrivere nel canonico.
- **15/15 prove locali PASS:** acquisizione simulata con dati di prova, rifiuto fonte corrotta, cache alterata, collegamenti simbolici, cambio URL non autorizzato, registri mancanti, gate CLI e stati di autorità. Nessuna chiamata alla rete né GitHub Actions avviata per queste prove.

## Comando sul checkout completo

```bash
# Solo controllo integrità; senza rete:
python -m experiments.cew_node02e.source_materialization --repo-root .

# Acquisizione esplicita, immutabile e verificata del PDF originale:
python -m experiments.cew_node02e.source_materialization --repo-root . \
  --acquire-primary-pdf --pdf-cache .cew-local/evidence/tavola2-2.pdf

# Controllo integrale prima del collaudo browser locale:
python -m experiments.cew_node02e.source_materialization --repo-root . \
  --pdf-cache .cew-local/evidence/tavola2-2.pdf \
  --raster-zip /percorso/archivio-primario-qualificato.zip
```

La cache `.cew-local` deve restare non tracciata. Non inserire il PDF originale nell'indice canonico usando il presente comando. Per il servizio HTTP già recuperato si impostano le variabili `CEW_TAV02S_RASTER_ZIP` e `CEW_TAV02S_PDF`; il servizio mantiene il controllo preventivo dei nove file.

## Stato e gate mancanti

- **PASS:** 15 prove locali del nuovo recuperatore; operazioni di isolamento e condizioni negative verificate.
- **HOLD:** il checkout completo con tutti i nove registri non è stato eseguito nel laboratorio locale della presente sessione. Il comando resta pronto da eseguire sul checkout GitHub dove essi sono già presenti.
- **HOLD:** originale PDF non materializzato sul filesystem locale del navigatore; l'acquisizione dal commit immutabile richiede un ambiente con rete. Non è stato eseguito il collaudo HTML+PNG+PDF+SourceWorkspace nello stesso browser.
- **HOLD separato:** il vecchio workflow `targeted-intersource-human-review` richiede l'artefatto ID `13168600387` attualmente non disponibile (HTTP 404). Non è stata lanciata CI per ripetere una procedura destinata al medesimo errore.
- **Invarianti:** originali immutabili, coordinate X/Y/Z non qualificate, niente scrittura canonica, nessun rilascio o approvazione ingegneristica.

**Prossimo passaggio causale:** eseguire i tre comandi sopra nel checkout con i file storici; successivamente far partire il servizio originale e acquisire una prova browser delle route `/drawings/TAV-02S`, `/api/drawing/render/TAV-02S?dpi=90`, `/api/source/pdf/TAV-02S`, con foto della navigazione e prova su dispositivo reale. Evitare nuovi moduli di riconoscimento fino a questa verifica.