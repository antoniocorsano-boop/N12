# CEW-NODE-02 — Caso verticale realmente eseguibile, TAV-02S:P32

Stato: **LOCAL_INTERACTIVE_PROTOTYPE_PASS / CEW_MAIN_VIEWER_NOT_YET_INTEGRATED**.
Data: 2026-12-04. PR: #187 draft; programma issue #196.

## Esito concreto
- `CEW_NODE02_VISUAL_REVIEW.html` standalone, singolo file offline generato dal grafo immutabile CEW-NODE-01. Evidenzia pilastri 31, 32, 33 su un ritaglio di un'anteprima derivata già esaminata; la selezione cambia le relazioni e il riferimento alla fonte.
- Pilastro 32: `SG-T02-02=31–32=6.25m` e `SG-T02-01=32–33=4.95m`. Quote reali prese dal grafo; interazioni mobile e desktop provate.
- X, Y, Z globali ND; **non** modello CAD/BIM/3D né strumento di calcolo. Le posizioni dei pulsanti nell'anteprima derivata non sono coordinate sorgenti o di misura. La prova non include il viewer CEW dell'applicazione principale, assente dai sorgenti della PR #187.
- Non viene scritto alcun dato, né richiesta alcuna firma professionale.

## Esecuzione

```sh
python -m unittest -q test_review.py
python build_review.py --graph ../cew_node01/governance/cew-node01/CEW_NODE01_GRAPH_REPLAY_v1.json --preview ../CEW_vista_TAV02_interassi.png --out ../CEW_NODE02_VISUAL_REVIEW.html
python browser_test.py
```

Il generatore richiede una foto già qualificata e il replay con digest esatto. Le prove browser usano `page.set_content` perché la navigazione `file://` e `http://127.0.0.1` è negata dal navigatore protetto dell'ambiente; questo aggira soltanto il blocco del **banco prova**, non è una dimostrazione di distribuzione Android/web. Nessuna richiesta HTTP di rete è necessaria al documento risultante: il PNG è incorporato.

## Risultato e limite
- 8/8 prove di contratto e negativi PASS, lettura/disegno con selezione 31 → 33 → 32 PASS su Chromium a 390px, verifica desktop a 1200px PASS.
- Verifica dimensione viewport e immagine caricata PASS.
- **Non è prova di integrazione nel prodotto CEW né della precisione spaziale delle coordinate dei marcatori.**

## Prerequisito successivo indispensabile
Recuperare il codice e il contratto del **visualizzatore CEW effettivamente pubblicato** (non presente nell'albero della PR #187), costruire l'adattatore che riceve `NODE01` e sovrappone i marcatori reali con riferimenti di sorgente. Verificare su dispositivo e stessa revisione. Vietato dichiarare conclusa NODE-02 su questo prototipo locale.