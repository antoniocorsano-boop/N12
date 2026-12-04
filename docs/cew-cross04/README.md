# CEW-CROSS-04 — Verifica indipendente dei tratti d’asse

Per avviare: `route({"stage":"INDEPENDENT_REMOTE_STROKE_DIRECTION", "source_root":"<directory raster originali>", "source_replay": <risultato CROSS02>})`.

Il motore cerca più tratti grafici separati e adatta una retta **solo a quei tratti**, mai ai valori delle quote o alle tacche. Confronta successivamente la retta prevista con la tacca: pilastro 18 scarto circa 12,1 px, pilastro 19 circa 3,4 px. La prova lascia il caso 4,05 m in sospensione di precisione; conferma visuale precedente invariata.

Comando di prova locale: `CEW_CROSS02_SOURCE_ROOT=<directory raster> PYTHONPATH=. python -m unittest -q tests.cew_cal01.test_crossing_engine tests.cew_cal01.test_source_axis_bridge tests.cew_cal01.test_direction_sensitivity tests.cew_cal01.test_multistroke_axis`.

Non autorizza ancore, calibrazione, scrittura canonica, convalida ingegneristica.