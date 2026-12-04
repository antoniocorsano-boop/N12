# CEW-NODE-02C — Revisione dell’interazione nel visualizzatore originale

**Data:** 4 dicembre 2026 · **Sorgente:** TAV-02S · **Stato:** PASS della vista grafica / HOLD del prodotto completo.

## Evidenza verificata

1. Il file originale `cew_drawing_viewer.py` è stato ricostruito localmente byte-per-byte, SHA Git blob `b9ffd46fdf6a9e57c91d5df9ef1b0b461733feaa`, e la sua reale funzione `build_viewer` è stata eseguita.
2. Il grafo originale `CEW_NODE01_GRAPH_REPLAY_v1.json` alimenta il connettore `viewer_bridge.py`: tre riferimenti di tacca 31, 32, 33 e i due interassi documentati 6,25 e 4,95 m. Le tacche non sono i centri dei pilastri.
3. L'originale PDF è stato verificato per SHA-256 nel commit archivistico immutabile. Il PNG 300 dpi contenuto nel pacchetto qualificato CEW-CAL-01 è stato verificato per SHA-256, quindi usato come sola immagine derivata per il collaudo.
4. **Chromium, 390 px e 1.200 px: PASS** su pagina generata dal codice storico originale, con SVG originale, zoom e rotazione funzionanti, selezioni 31→33→32 via marcatori e pulsanti di almeno 44 px, selezione tramite tastiera, nessun errore JavaScript; a 390 px nessuno scorrimento orizzontale.
5. **14/14 prove Python PASS** per source gate, geometria di presentazione, controlli negativi, HTTP locale e sicurezza della fonte non disponibile.

## Limiti da mantenere espliciti

- L'ambiente di prova impedisce l'apertura diretta di localhost (`ERR_BLOCKED_BY_ADMINISTRATOR`), quindi la prova Chromium usa l'HTML realmente generato da `build_viewer` con `page.set_content`; l'immagine verificata viene inserita come `data:` URI. I controlli delle route HTTP sono stati eseguiti separatamente mediante il servizio Python, non nello stesso navigatore.
- Il collaudo locale importa **il visualizzatore storico originale**, ma utilizza un piccolo modulo `cew_source_evidence_workspace.py` di prova per fornire i registri. La versione storica completa di questo modulo, con sette registri associati, è stata recuperata **su GitHub nello stesso commit precedente**; non è inclusa nell'esecuzione di navigazione locale. Non dichiarare ancora la completa integrazione del prodotto.
- La `Page` TAV-02S è registrata in RAM per la visualizzazione, **non** come registrazione canonica persistente. Le coordinate globali X, Y, Z restano ND; nessuna promozione geometrica è autorizzata.
- L'originale PDF non è materializzato sul filesystem locale del navigatore; il relativo comando è chiaramente indicato come «PDF originale da acquisire» e la route risponde `503`.
- Non sono stati verificati Android, installazione, persistenza delle decisioni o uso professionale reale.

## Conseguenza operativa

Il percorso utile per il tecnico è ormai visibile e funzionante nella pagina originale: **scegli pilastro → leggi relazioni → consulta la tavola**. La prossima verifica conclusiva è eseguire il modulo `cew_source_evidence_workspace.py` originale nell'intero host, con asset e route originali, e poi collaudare un dispositivo reale. Evitare nuovi moduli di lettura sino al completamento di questo passaggio.