# CEW-NODE-02F — Collaudo dei moduli storici effettivi

## Risultato implementato

`experiments/cew_node02f/real_host_qualification.py` carica l'ambiente documentale da tutti i **nove file storici identici ai blob GitHub**, e importa i veri moduli `cew_source_evidence_workspace.py` e `cew_drawing_viewer.py` dalla directory isolata. La prova verifica esplicitamente che non vi siano moduli di prova già caricati con lo stesso nome.

Con PDF originale e raster disponibili, lo stesso programma presenta la vera pagina del visualizzatore attraverso HTTP locale ed esegue controlli sulle route per HTML, PNG, PDF, provenienza e rifiuti. La selezione del pilastro 32 nel browser è abilitabile tramite `--browser` quando il browser può collegarsi al servizio locale.

Il PDF TAV-02S **deve essere l'originale verificato**, lunghezza 660309 B, SHA256 `cd03839589e60ee46b3fd398d6a9fabca1a446859e6693a47d0f83d0e930520f`; non è ammissibile un PDF sintetico o una copia ricostruita dal raster. Il raster 300dpi è verificato a parte attraverso il manifesto SHA256 già qualificato.

## Esecuzione

Dal checkout N12 del commit candidato:

```bash
python -m experiments.cew_node02e.source_materialization \
  --repo-root . --pdf-cache /percorso/sicuro/TAV-02S.pdf \
  --raster-zip /percorso/cew-cal01-structural-grid-primary-sources-02c637e4.zip \
  --acquire-primary-pdf

python -m experiments.cew_node02f.real_host_qualification \
  --repo-root . --pdf /percorso/sicuro/TAV-02S.pdf \
  --raster-zip /percorso/cew-cal01-structural-grid-primary-sources-02c637e4.zip \
  --report /percorso/CEW_NODE02F_REAL_HOST_EVIDENCE.json --browser
```

Il primo comando può acquisire il PDF soltanto da **archivio immutabile** e solo su richiesta esplicita, con verifica SHA256 e dimensioni. Il secondo comando lavora soltanto sui byte locali verificati. Non esegue modifiche canoniche, modelli automatici, invii di risultati o avvii di GitHub Actions.

## Stato delle evidenze

- Codice dei nove file storici: già presente nel candidato GitHub, protetto da controllo degli hash Git blob.
- Vista originale e adattatore: prova precedente PASS su navigatore tramite HTML realmente prodotto dal visualizzatore.
- HTTP con fonte assente: PASS e risposta 503 esplicita.
- **Collaudo completo con PDF originale materializzato nel laboratorio corrente: NON ESEGUITO.** Il filesystem disponibile contiene il raster ma non il PDF TAV-02S, né tutti i registri storici; non attribuire un PASS fittizio.
- Collaudo mobile Android: NON ESEGUITO.
- Primo nodo XYZ metrico: 0. Scritture canoniche: 0.

## Vincoli e prossimo criterio di chiusura

Conservare il collegamento al vero SourceWorkspace. Il gate della fase successiva è produrre una ricevuta reale con `original_full_workspace_http=PASS` e `real_http_browser=PASS` con byte originali verificati; altrimenti HOLD motivato. L'artefatto CI predecessore `13168600387` manca e non deve essere sostituito senza prova di equivalenza SHA256.