# CEW-CROSS-03 — Sensibilità direzionale delle intersezioni

Strumento richiamabile per fase dal selettore del processo, non una conferma di sicurezza strutturale.

## Esecuzione

Dal progetto Python con i moduli CEW-CROSS-01/02 installati, chiamare `route({"stage":"DIRECTION_SENSITIVITY_QUALIFICATION", "source_replay": <risultato CEW-CROSS-02>})` oppure `qualify_directions(replay, expected_source_sha=SOURCE_SHA)`.

L'uscita distingue: stabilità diagnostica di brevi prolungamenti, attesa di ulteriore attestazione per assi lunghi, e controllo separato 8–4. Il valore della quota non viene adattato ai pixel.

La perturbazione di ±1 pixel per estremo del tratto è una verifica di sensibilità non probabilistica: **non** è un intervallo di confidenza misurato né un'approvazione della direzione.

## Stato delle conferme

L'utente ha confermato sul piano professionale le corrispondenze visive delle tavole mostrate. Questa evidenza non è una firma di verifica ingegneristica, né autorizza il calcolo strutturale o l'aggiornamento della geometria canonica.

## Riproducibilità

`CEW_CROSS02_SOURCE_ROOT=<directory dei raster 300dpi> python -m unittest -q tests.cew_cal01.test_crossing_engine tests.cew_cal01.test_source_axis_bridge tests.cew_cal01.test_direction_sensitivity`

Senza raster si può eseguire il modulo di pura sensibilità; le prove dipendenti dalla sorgente non devono essere dichiarate superate se saltate.