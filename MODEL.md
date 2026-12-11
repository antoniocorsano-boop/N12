# MODEL.md — Contratto permanente del modello N12 / CEW

**Versione 1.0 — 11 dicembre 2026. Adottato dal responsabile del progetto.** Questo documento integra [AGENTS.md](AGENTS.md), il [quadro CEW-WORKFLOW-REFERENCE-01](docs/CEW-WORKFLOW-REFERENCE-01.md), il protocollo canonico e il [piano #196](https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7611343181). Non costituisce promozione M0-G né certificazione tecnica dell'edificio.

## 1. Finalità e fonte comune
N12 è il caso pilota per uno strumento riusabile di studio digitale degli edifici esistenti: navigazione, interrogazione, elaborati, documentazione e, nei rispettivi perimetri qualificati, studi specialistici e scenari di intervento. Preservare CEW-SYSTEM-ENGINEER-01, CEW-SOLID-01 e CEW-LOTTO-01; nessun nuovo fronte parallelo. Master geometrico Blender + regole semantiche/versionate come fonte comune; IFC derivato e sincronizzato. Un candidato preparato tramite IFC è transazione sulla stessa base, non un secondo master. Conservare identità CEW/GUID e relazioni di sostituzione. WIP=1.

## 2. Autorità, evidenza e tempi
Separare progetto storico, osservazione dello stato reale e scenari futuri. Preservare gli originali; per lo stato reale un riscontro pertinente esplicito prevale sul disegno storico incompatibile limitatamente alla proprietà confermata. Non convertire RIF in MIS/DOC; non cancellare conflitti. DOC/MIS/RIF/INF/INC/ND restano distinti; unità, datum, linea di riferimento e tolleranze devono essere documentati. Valore non noto = null/ND. Regole generali riusabili distinte da parametri propri dell'edificio. Il registro deve legare ogni regola a ID, ambito (edificio/ala/faccia/livello/campata/famiglia/GUID), fonte, stato, eccezioni, applicabilità, versione e risultato PASS/FAIL/ND/NOT_RUN. La chat non è deposito canonico. Conservare foto e geometrie private in Libreria, non in Git pubblico.

## 3. Regole permanenti iniziali
Il seme leggibile dal software è [N12_BALCONATE_v1.json](governance/cew-model-rules/N12_BALCONATE_v1.json); va esteso riconciliando regole precedenti, senza duplicarle. Non è un registro esaustivo. Le regole adottate sono vincoli di rappresentazione, non misure certificate.

| ID | Vincolo |
|---|---|
| CEW-RIF-IMP-01 | Solai interni delimitati dalla maglia delle travi; distinguere aggetti documentati. |
| CEW-RIF-BAL-01 | Omologia dei balconi anteriori pertinenti G1/G2/G3; mantenere eccezioni e balcone R66 senza duplicazione. |
| BAL-001 | Profondità comune degli aggetti dei balconi; valore numerico ND, misurare da linea di innesto pertinente. |
| BAL-002 | Lunghezze variabili per istanza, da determinare. |
| BAL-003 | Nessuna balconata sul prospetto posteriore G1. |
| BAL-004 | Balcone G1 dell'ala destra presente nello stato reale anche se assente negli architettonici storici. |
| BAL-006 | Balconate posteriori G2/G3 presenti. |
| CEW-R78-CORNICE | Preservare le riseghe reali del cornicione, senza normalizzazione indiscriminata. |

Non assegnare orientamenti geografici sulla base di una fotografia. G1/G2/G3 sono identificativi locali del modello. B02/B03 retro e B04 ala destra sono associazioni candidate INF, non ancora corrispondenze confermate. Non convertire la sagoma storica in geometria reale né scambiare estensione in pianta per profondità misurata.

## 4. Gate per ogni lotto
1. Base e ambiente verificati, fonti e regole applicabili identificate; manifesto preventivo con identità e differenze previste.
2. Verifiche causali positive/negative e audit sui dati effettivi. FAIL blocca consolidamento della proprietà; ND/NOT_RUN rimane riserva, non PASS. Se un dato è insufficiente, evitare creazione o promozione fisica.
3. Controlli geometrici, topologia con superfici intenzionali distinte da difetti, unità/datum, semantica IFC, relazioni, GUID, interferenze effettive (AABB solo candidati), integrità e regressioni.
4. Sincronizzazione e riapertura di entrambi i modelli, collaudo visivo reale e report per ciascun uso. Riusare CEW-LOTTO-01 e qualificare eventuali nuove operazioni prima dell'impiego produttivo.
5. Conservare una sola coppia corrente attestata, manifesti e fascicolo riproducibile; aggiornare piano #196. Le riserve bloccano gli usi che ne dipendono, non automaticamente quelli indipendenti. Nessun computo da proxy illustrativi, nessun uso strutturale o esecutivo non qualificato.

## 5. Checkpoint pilota G0/G1 — R90
R90 IFC e BLEND recuperati e SHA-256 confermati. IFC riaperto in runtime isolato IfcOpenShell 0.8.5; 1196 record (1192 con geometria), estrazione identica al riferimento R90. Fascicoli R90/residui/lotto 14/14, 5/5, 36/36; runtime 1749/1749. Audit planimetrico effettivo B01–B04: nessuna sovrapposizione con IfcSlab nella finestra nominale dei tre livelli; G2/G3 contengono esclusivamente porzioni di proxy nel perimetro di confronto, G1 nessuna delle quattro classi considerate. Non dimostra assenza fisica, non misura profondità. 12/12 prove unitarie sui predicati (assenza, presenza, uguaglianza, ND e rifiuti); associazione faccia/campata e verifica completa delle geometrie ancora ND. Il master Blender non è stato riaperto in questa tranche; nessuna modifica R90.
Fascicolo privato `/Civil Existing Workflow/CEW_GEO_GOV_PILOTA_01.zip`, SHA-256 `fc842938880d0849a201c41c3124c730172f4226247bea20534a1e8ae67f774f`, 8/8 impronte e CRC PASS. Contiene fotografia, rapporto, codice, prove, istruzioni e tavola comparativa, senza duplicare i modelli.
**Prossimo gate:** associare le facce e le campate alla fotografia e al modello; determinare linea di innesto, profondità comune e lunghezze, poi applicare la modifica incrementale solo alle geometrie determinate e collaudare la coppia. Mantenere B prima di C/D/A; niente nuovo ciclo a parità di evidenze.
