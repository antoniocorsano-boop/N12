# CEW-XYZ-01 — Prima verifica diretta di sorgente originale

Data: 2026-12-04 · Issue #196 · PR #187 in bozza.

## Fatto verificato
- Riprodotto `tav5-primary.pdf` dall'artefatto locale già qualificato `cew-cal01-primary-dimension-discovery-02c637e4.zip`.
- 744.562 byte; SHA-256 `2143dbcfb101c7a83d0c5c7a59a11ceabdaf7d8b2568a7aeeae61fa60e66f580` corrispondente al registro originale di TAV.5.
- 1 pagina; superficie PDF 1683,72×3007,08 punti; 0 caratteri nativi. Esame visivo del rendering: **carpenteria in pianta**, con reticolo di elementi strutturali; nessuna quota di livello Z con datum verificata in questa lettura.
- Tutti gli altri 17 PDF rimangono **non esaminati nel contenuto**; non dichiararli privi di informazioni altimetriche.

## Motore riutilizzabile
`experiments/cew_xyz01/xyz01_source_audit.py`: SHA-256 obbligatorio, conteggio pagine, disponibilità testo nativo, ruolo visivo separato dal riconoscimento automatico, stati Z/HOLD. Test `tests/cew_xyz01/test_xyz01_source_audit.py`: **8/8 PASS con PDF originale**, **2 PASS/6 SKIP senza PDF**; l'assenza del file non promuove alcun dato.

## Stato
Quote Z qualificate: 0. Identità verticali tra tavole qualificate: 0. Nodi XYZ: 0. Ancore metriche: 0. Nessuna scrittura canonica, nessuna distribuzione e nessuna nuova CI manualmente avviata.

## Prossimo blocco
Acquisire esattamente il contenuto originale dei 17 PDF rimanenti dal commit `78c20a52…`, verificarne SHA-256, ispezionare le pagine e classificare sezione/prospetto/carpetenteria/dettaglio con riferimenti di livello Z, datum e identificazioni dei pilastri. Confrontare con il registro dei pilastri senza assumerlo fonte primaria.
