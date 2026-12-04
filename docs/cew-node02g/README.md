# CEW-NODE-02G — Consultazione autonoma del visualizzatore storico

Origine: deposito CEW-DEPOT-01 verificato, PDF primario TAV-02S SHA-256 cd03839589e60ee46b3fd398d6a9fabca1a446859e6693a47d0f83d0e930520f e raster qualificato SHA-256 3859ec89efdf40d6b3d1279d3509784849bb47f7c949a6a8113835e6586d642f.

Produzione: `build_portable.py` importa e attesta i due moduli storici e tutti i 9 file originari; modifica solo i collegamenti alle risorse dell'HTML generato, incorporando immagine per consultazione e PDF primario identico. Nessuna riscrittura del motore grafico, nessuna coordinata X/Y/Z dichiarata.

Prove: 8/8 contratti negativi/locali PASS; Chromium 390 px e 1200 px, 14/14 test funzionali PASS; selezione 31→33→32; zoom, rotazione, reset, visibilità raster e PDF; nessun errore JavaScript e nessun superamento orizzontale. Questo è un collaudo del file HTML autonomo con `page.set_content`, **non** una verifica browser delle route HTTP, che restano bloccate dall'ambiente. Il PDF è incorporato in un link `data:`: alcuni navigatori mobili possono limitarne l'apertura.

Il file HTML può essere aperto senza connessione, ma non include persistenza delle revisioni né il modello 3D. Vista di sola lettura; nessuna promozione canonica.

La prova dell'intero prodotto installato, la distribuzione riservata e Android restano HOLD.