# MODEL.md — Contratto permanente del modello N12 / CEW

**Versione 1.1 — 11 dicembre 2026. Adottato dal responsabile del progetto.** Questo documento integra [AGENTS.md](AGENTS.md), il [quadro CEW-WORKFLOW-REFERENCE-01](docs/CEW-WORKFLOW-REFERENCE-01.md), il protocollo canonico e il [piano #196](https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7611343181). Non costituisce promozione M0-G né certificazione tecnica dell'edificio.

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


## 6. Contratto unico di riconciliazione per famiglie
Riferimento CEW-FAMILY-RECONCILIATION-01, adottato. Distinguere famiglia geometrica, tipologia, istanza, gruppo omologo e sistema funzionale; un elemento può partecipare a più sistemi senza duplicazione. Un profilo specifica proprietà attese, parametri comuni e variabili, riferimenti locali, relazioni, eccezioni, predicati, criteri di evidenza e ammissione. Associare identità CEW/GUID, fonti per proprietà, stato, geometria effettiva e perimetro; classe IFC, nome o somiglianza non bastano per identificazione fisica. Regole di tipo non propagate indiscriminatamente alle istanze.

| Fase | Operazione comune |
|---|---|
| F0 | Verificare base, hash, ambiente e regole preesistenti. |
| F1 | Inventariare famiglia, istanze, riferimenti, proxy, assenze confermate, eccezioni e casi incerti. |
| F2 | Riconciliare datum, livelli, assi, facce/linee di riferimento e fonti. |
| F3 | Separare invarianti, parametri locali, omologie ed eccezioni. |
| F4 | Confrontare atteso/effettivo per proprietà e relazione; PASS, FAIL, ND, NOT_RUN o non applicabile motivato. |
| F5 | Manifesto preventivo e prove causali; dipendenze da controllare senza modifica implicita. |
| F6 | Transazione CEW-LOTTO-01, controlli specifici, riapertura IFC/Blender e riscontro visivo. |
| F7 | Consolidamento per proprietà e uso, fascicolo unico, registro e piano permanente. |

Profili iniziali: pilastri (assi/sezioni/livelli), travi emergenti/a spessore (riferimento, sezione, relazione all'impalcato), fondazioni (datum, tipologia, geometria e relazioni), solai (contorni, quote, spessore, vani e maglia), balconi/terrazze (innesto, profondità, lunghezza, livello ed eccezioni), scale (rampe, pianerottoli, vano e quote), coperture (falde, colmi, gronde e raccordi), involucro (campate, aperture, host). Sono proprietà da documentare, non formule di dimensionamento. Applicare per priorità del lotto attivo; nessun nuovo motore.

## 7. Maturazione delle conoscenze disciplinari
Riferimento CEW-ENGINEERING-KNOWLEDGE-01, adottato. Il patrimonio disciplinare evolve a partire dai quesiti del lotto: fonte pertinente e verificata → principio riformulato → condizioni/assunzioni/eccezioni → regola versionata con ambito, dati minimi, tolleranze motivate, predicato e politica d'esito → prove positive, negative, limite e ND → applicazione reale → revisione indipendente per usi specialistici → regressioni e riuso. Stati della conoscenza separati da DOC/MIS/RIF/INF/INC/ND dei fatti edilizi. Un principio teorico orienta la diagnosi ma non sovrascrive lo stato reale; una relazione IFC o un contatto geometrico non prova una connessione resistente. Requisiti normativi verificati puntualmente per vigenza e applicabilità; nessuna attestazione di conformità o sicurezza implicita.

Registro iniziale: [CEW_ENGINEERING_KNOWLEDGE_v1.json](governance/cew-model-rules/CEW_ENGINEERING_KNOWLEDGE_v1.json). Tre principi con fonti buildingSMART consultate, limitati alla rappresentazione BIM e al metodo informativo; la maturazione delle discipline scientifiche specialistiche resta progressiva. IDS non esegue controlli geometrici: valutare IfcTester per i requisiti informativi senza nuova installazione; non dichiararne l'integrazione prima della prova.

## 8. Prima applicazione comune su R90 (F0–F4 parziale)
Fascicolo privato `/Civil Existing Workflow/CEW_FAMILY_KNOWLEDGE_01.zip`, SHA256 `4a6b95d881f7e58cfdd041cf4af8eaae808197887a0fa255c4e5e9aa38eebad4`, 15236 byte, CRC e 11/11 impronte PASS. Contiene adattatore di sola lettura, profili, osservazioni, prove, rapporti RED/GREEN e riferimenti alle fonti. Estrazione 1196 record SHA256 083feb991306472ccd655eea276cc3926a4b41ae79b4fbaced74039362d84314 verificata. Prima selezione per gruppo troppo ampia (16 annotazioni, 24 proxy), corretta con GUID espliciti e rifiuto dei mancanti. 28/28 prove: 16 nuove, 12 ereditate. Profilo BAL B01–B04: 8 annotazioni, 12 proxy; cinque regole ND. Secondo profilo: 41 campi interni nominali IfcSlab, 11/10/10/10 per G1–G4; controllo CEW-RIF-IMP-01 NOT_RUN. Inventario PASS non significa conformità geometrica né completezza fisica. Osservazioni di binding devono essere qualificate a monte; il preflight non riconosce automaticamente le facce. Non ancora cablato al comando CEW-LOTTO-01, nessuna R91, Blender non riaperto; hash della coppia R90 riconfermati. Prossimo gate: completare associazioni e linee di innesto delle balconate, poi F5–F7 su dati determinati. La seconda famiglia non è una nuova lavorazione geometrica.

### Evidenza complementare: proiezione geometrica e inventario travi
Il fascicolo privato `/Civil Existing Workflow/CEW_FAMILY_RECONCILIATION_01.zip` (SHA-256 `5c11ab8ed473d13ea9b8cac7ea095c550c0d835c0caca0fec47db31af3ff6f09`, 21015 byte, CRC e 8/8 impronte PASS) conserva 21/21 prove locali. È un supplemento sperimentale da cui riusare i predicati verificati, non un secondo adattatore operativo. Non sommare le suite, che si sovrappongono. La selezione BAL più ampia (54 record: 16 annotazioni, 37 proxy e 1 solaio nominale) non è confrontabile direttamente con il perimetro B01–B04. La stessa interfaccia sperimentale individua 200 entità IfcBeam con provenienza trave/fascia; non ne accerta la tipologia reale. Cinque proprietà BAL e una BEAM restano ND. La proiezione ortogonale è provata unitariamente su quattro casi sintetici, non ancora applicata a una faccia reale senza linea di riferimento confermata. Il registro conoscenze conserva le fonti puntuali; IDS resta non implementato. Conservare il fascicolo canonico CEW_FAMILY_KNOWLEDGE_01 come riferimento per il procedimento, senza aprire un lotto parallelo; il prossimo gate B e R90 non cambiano. Nessuna modifica geometrica, nessuna R91 e nessuna nuova qualifica professionale.

### CEW-BAL-BINDING-01 — Riconciliazione nominale degli innesti (11 dicembre 2026)
R90 IFC/BLEND e l'estrazione già attestata verificati per SHA-256; riuso di candidate_R87.json (SHA-256 `64214c64f052ec0c1b7ed57435563979b4c75f61743ed84c19fcd8c3dee9790b`) e predicato di proiezione del fascicolo complementare. Non ripetuto l'audit dell'intero IFC. La sovrapposizione della sagoma storica G2 con la riserva G1 R87 è B01 2,60%, B02 0,00%, B03 0,62%, B04 85,90% (6,1151 m² nominali di intersezione su 7,1189 m² della sagoma). R87 deriva dalla sagoma R40 strutturale nominale e sottrazioni; R84 ha derivazioni in comune, non sono misure indipendenti. Riscontro compatibile con RIF: assenza balconate posteriori G1 e presenza terminale destro. Non promuovere la corrispondenza al reale a DOC/MIS: ancora INF. Otto linee di innesto storiche candidate G2/G3, estensioni nominali perpendicolari 1,446–1,624 m, non profondità comune accertata. Non scegliere media o valore convenzionale. Identificate 17/18 travi nominali delle catene selezionate confrontando identità e quota sommitale geometrica; P8/P16 G1 rappresentati ma P8–P16 G1 non identificata con la stessa sigla. Non inferire assenza reale o schema resistente.

**Regola di processo riusabile F2:** separare il contenimento spaziale IFC dal riferimento geometrico dell'impalcato. Per gli accoppiamenti candidati verificare insieme identità, datum, quota, posizione e fonte, non filtrare esclusivamente per etichetta del piano. In caso di discordanza conservare la riserva, non correggere automaticamente l'appartenenza o la struttura.

Fascicolo privato `/Civil Existing Workflow/CEW_BAL_BINDING_01.zip`, 188613 byte, SHA-256 `7573178fe47a55e4de4b8fc5afa9c155cd548d715d8a722f9f5be87edbae2090`; CRC e 7/7 impronte PASS. 12/12 nuove prove unitarie, controllo preliminare F5 non autorizzativo: cinque requisiti irrisolti, nessun manifesto di modifica. Non ancora cablato al comando CEW-LOTTO-01, nessuna R91, nessuna riapertura Blender, R90 invariata. Prossimo gate B: verificare puntualmente B04/P8–P16 e linee di innesto sulle fonti, acquisire valore della profondità comune e lunghezze/contorni effettivi per istanza, quindi qualificare il collegamento al manifesto sul candidato determinato. Non ripetere inventari a parità di base; nessun nuovo fronte o verifica strutturale.
