# AGENTS.md — N12 / Civil Existing Workflow (CEW)

## 1. Mandato permanente
Questo file è il punto di ingresso obbligatorio per ogni agente e ogni nuova conversazione che opera su N12. Leggerlo prima di proporre modifiche, ripetere verifiche o chiedere all'utente di recuperare materiali. Non sostituisce il Registro Master, il piano permanente o i fascicoli tecnici.

- Repository canonico: https://github.com/antoniocorsano-boop/N12
- Piano permanente e cronologia operativa: https://github.com/antoniocorsano-boop/N12/issues/196 (leggere anche gli ultimi commenti).
- Riferimenti di struttura e regole di evidenza: README.md, docs/, data/raw/, data/canonical/, evidence/, archive/, scripts/, model/.
- Git conserva lo stato canonico; i depositi riservati conservano originali, ambienti, master Blender, fascicoli e ricevute. La chat non è la fonte di verità.
- Prima di ogni modifica verificare repository, ramo, HEAD, stato locale e lavorazioni parallele. Non sovrascrivere candidati o originali.

- Quadro architetturale permanente CEW: [CEW-WORKFLOW-REFERENCE-01](docs/CEW-WORKFLOW-REFERENCE-01.md), schema versionato della filiera e ciclo di collaudo; consultarlo per le decisioni architetturali. Lo stato operativo resta nel piano #196.

## 2. Procedura obbligatoria di ripresa
1. Leggere questo file, README e il piano #196 con gli ultimi commenti. Identificare ultima revisione attestata, prossimo intervento, riserve, autorizzazioni e lavori in corso.
2. Cercare i materiali per nome e percorso nel deposito autorizzato (Libreria ChatGPT o archivio locale già recuperato); non chiedere nuovi caricamenti prima di avere verificato le fonti disponibili. Non presumere che /mnt/data o altre directory temporanee persistano.
3. Recuperare il fascicolo dell'ultima revisione, il master relativo e solo le basi necessarie al confronto. Verificare SHA-256, manifesto, CRC e identità del master rispetto al fascicolo. Se le evidenze divergono, diagnosticare prima di procedere; non tornare a una revisione precedente senza registrare la ragione.
4. Recuperare l'ambiente qualificato secondo §3; verificarne impronte, versione, compatibilità, avvio reale e accesso ai file. Usare l'ambiente già disponibile se verificabile. Nessuna nuova installazione o dipendenza per mera dimenticanza.
5. Eseguire esclusivamente le verifiche pertinenti al lotto attivo, riusando risultati precedenti se candidato, condizioni e perimetro coincidono. Distinguere controlli ereditati, nuovi controlli eseguiti e controlli non eseguiti.
6. Conservare output, manifesti, log, versioni, decisioni, riserve, ricevute e istruzioni di riproduzione nel fascicolo; aggiornare #196 con riferimento esatto al deposito, SHA-256, esiti, prossimo passo e stato effettivo. Aggiornare questo file soltanto quando cambiano le regole permanenti, i riferimenti di recupero o il checkpoint sintetico. Nessuna duplicazione dei piani.
7. Alla ripresa successiva, privilegiare il checkpoint più recente documentato e verificato; la tabella §4 è una base di recupero, non una sostituzione del piano aggiornato.

## 3. Ambiente condiviso — riuso TRAMA / Atlas
Blender è una capacità già acquisita e qualificata nell'ecosistema; non è necessario creare un nuovo motore per N12. Non confondere gli script artistici Atlas con validatori geometrici specifici di CEW.

| Risorsa | Deposito autorizzato (percorso Libreria ChatGPT) |
| --- | --- |
| Ambiente di recupero Blender | /TRAMA/TRAMA-BLENDER-DEPENDENCY-RECOVERY-01.zip |
| Qualificazione Blender | /TRAMA/TRAMA-BLENDER-QUALIFICATION-01-R3.zip |
| Integrazione Atlas | /TRAMA/TRAMA-BLENDER-ATLAS-INTEGRATION-01-R5.zip |
| Corpus originale CEW | /Civil Existing Workflow/CEW-ORIGINAL-CORPUS-01/CEW_ORIGINAL_CORPUS_01.zip |
| Persistenza Git e recupero CEW | /Civil Existing Workflow/CEW-PERSISTENCE-01/ |

Riferimenti di filiera: https://github.com/antoniocorsano-boop/trama-ecosistema/issues/340 e https://github.com/antoniocorsano-boop/trama-ecosistema/issues/354; repository https://github.com/antoniocorsano-boop/Curriculum-Atlas.

Il pacchetto di recupero Blender è stato individuato in Libreria (391606634 byte); recuperarlo e verificare il suo manifesto prima dell'esecuzione. Versione verificata R64: Blender 5.2.3 LTS; ZIP di recupero SHA-256 `e630126b853d188a376a5dbb44b593796b686a7c9f1fd17c5539811eb10928fe`, manifesto 6/6 PASS. Confermare versione e avvio mediante il binario effettivo al ripristino. Utilizzare avvio locale senza interfaccia ove appropriato, sola lettura per gli audit, copia distinta per eventuali modifiche autorizzate. Non considerare disponibile un ambiente soltanto perché documentato. Se il deposito non è accessibile, registrare il blocco specifico; non sostituire il software con simulazioni.

### CEW-BIM-RECOVERY-01 — filiera IFC locale permanente
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7598506651. Libreria `/Civil Existing Workflow/CEW_BIM_RECOVERY_01.zip`, 68947972 byte, SHA-256 `5edbb1bd2cc3b98b823d2229f9af0e04860ce96175c364f3223627d5cc06158c`. CRC e 1749/1749 impronte PASS dopo estrazione separata; smoke isolato PASS. Snapshot di otto distribuzioni installate, non include interprete/OS; richiede Linux x86_64 CPython 3.13 compatibile (test 3.13.5/glibc 2.41). Non modificare Python globale. Blender resta nel deposito TRAMA sopra indicato, presenza archivio confermata, avvio da riprovare al ripristino.
- Ripresa: estrarre ZIP, verificare SHA-256 del pacchetto e SHA256SUMS interno, leggere LEGGIMI.md e manifest.json, eseguire `python3.13 -I -S run.py smoke`. Procedure R79/R80 archiviate. `run.py export_ifc.py <fascicolo R79> <output distinto>` riproduce R80; `run.py audit_ifc.py <IFC candidato> <report.json> <IFC precedente>` esegue audit in sola lettura e confronto GUID. Anteporre sempre `python3.13 -I -S`. Esportatore R80 storico con conteggi e nome fissi: adattare esplicitamente ai nuovi candidati, non dichiararlo universale. Nessuna nuova rete o CI per collaudo ordinario.
- Rigenerazione R80 in ambiente isolato PASS: 1068/1068 GUID comuni; nessuna variazione di geometria triangolata, placement, classe o contenimento; lettura geometrica 1068/1068, 0 segnalazioni schema base senza EXPRESS. SHA file differente, non identità binaria. L'audit riepiloga classi, livelli, gruppi, relazioni, topologia; confronto non approvazione automatica e non verifica delle interferenze o strutturale.
- Fonte canonica: master geometrico Blender + regole semantiche versionate, IFC derivato. Ogni modifica semantica approvata deve rientrare nelle regole o metadati sorgente; evitare divergenza Blender/IFC. Lotti: controlli locali selettivi, IFC temporaneo dopo lotto coerente, audit automatico e confronto con precedente, controllo visivo, archiviazione soltanto del consolidato. Conservare GUID e motivare modifiche, preservare originali. Distinguere le superfici aperte intenzionali dai difetti; non chiudere indiscriminatamente. Visualizzatore interattivo ancora da qualificare riusando strumenti esistenti, nessuna nuova applicazione.
- Priorità consolidamento: classi provvisorie e livelli mancanti, relazioni parete-vano-serramento supportate, topologia e anomalie architettoniche. R80 e R79 invariati.

## 4. Checkpoint di recupero — 10 dicembre 2026
Ultimo master geometrico attestato: **R63**, https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7584536647.
- Fascicolo: /N12_R63_fascicolo.zip (radice Libreria, 1410081 byte).
- SHA-256: 477690fb6f8deb3b4b5f41dde05b8504d44ba88767dcc5b8fd9b3cbe6e4b944e.
- Master: /N12_R63_informativo.blend; verificarne l'identità col membro del fascicolo.
- Base di confronto: /N12_R62_fascicolo.zip; SHA-256 21bdf02a255387a2cdef1ece86da963226a2e71a83aef68bb1286d41c7f8dfab; verbale https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7584335628.
- 1929 oggetti Blender (non 1929 componenti edilizie distinte), 18 tavole originali, 254 provenienze residue ricondotte ai registri di gruppo/revisione, 1 camera non edilizia, 11 famiglie di riserve conservate. Il collegamento di gruppo non equivale a fonte metrica puntuale.
- **R64: ultimo fascicolo di verifica attestato**, primo lotto C: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7585372509. Libreria `/N12_R64_fascicolo.zip`, 800514 byte, SHA-256 `4e86e8c354e32feedf931a838d88770c359d48b98b4d21c9e588a7bfa8ac155d`, 19/19 impronte e CRC PASS. Master R63 invariato SHA-256 `d33b6cf5dd1406faf528bf232b18f1b03c41025fa04f2ce9de88cd31e7f029e2`; non cercare un nuovo .blend R64. PASS integrità/fruibilità/inventario di studio; HOLD validazione metrica, raccordi puntuali e uso strutturale/esecutivo. Undici riserve conservate. Prossimo lotto C: raccordi falde/torrino, elementi emergenti e completezza rappresentativa, riuso R25/R47/R49/R58. Non ripetere l'audit R64 a parità di base.
- Se il materiale viene spostato, aggiornare i riferimenti di deposito nel piano #196; cercare prima il nome esatto e verificare le impronte, non ricostruire per analogia.

### R65 — candidata successiva al master R63 (10 dicembre 2026)
- Ultima candidata di studio, non ancora approvata dall'ideatore: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7586132330.
- Libreria: `/N12_R65_studio.blend`, 1408771 byte, SHA-256 `c78ce962fefaf530a28942893d72d4eb930324e7dd4896e64e86a6e04ef8ac9f`; `/N12_R65_fascicolo.zip`, 8290679 byte, SHA-256 `6cc9a641201904ffe972da6a5366b81475134766c4a5c834e12891671fcb796f` (25/25 impronte, CRC PASS). Master R63 conservato quale base di confronto; non ripetere R64/R65 a parità di evidenze.
- Mandato RIF: solai inclinati con spessore, due garage frontali nell'ala inferiore e altre pareti tamponate, posa fondazioni comune e zero PT con ABCD più alti, aperture mansarda fronte, due porte-finestre angolo, corrispondenza aperture tra tre livelli, torrino più alto per finestrone lato colmo, correzione muro curvo.
- Esiti e limiti: 1929 geometrie/trasformazioni originarie conservate, 199 nuovi oggetti, 123 solidi chiusi, 66 aperture nominali congruenti; 9 intercettano pilastri nei tre gruppi 01/P9, 06/P6, 15/P32. Non modificare la carpenteria per risolvere tali conflitti. Spessore verticale 20 cm e rialzo torrino 1,20 m sono scenari nominali; lato finestrone da confermare. R54 muro e terrapieno disattivati e conservati, nuovo tracciato HOLD per insufficienza della lettura continua dell'ortofoto; recuperare fonte utile e non inventare curva. Le due aperture garage sono inviluppi di campata, non luci accertate. Tutte le riserve R64 restano aperte.
- Prossimo: riscontro visivo dell'ideatore, nuova evidenza del muro, confronto documentale dei tre gruppi interferenti, conferma torrino e raccordi. Le viste pulite omettono temporaneamente alcuni elementi alti soltanto nel rendering; il master conserva gli elementi strutturali.
 
### R66 — ultima candidata di studio (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7586772103. Non ancora approvata dall'ideatore; base R65 conservata.
- Libreria: `/N12_R66_studio.blend`, 1430380 byte, SHA-256 `4806b8a1d9f33412341fba9c4a7da95dba254455582c1401826e25b1370fc128`; `/N12_R66_fascicolo.zip`, 2195462 byte, SHA-256 `e7c861554444a46a2cbaf0cfafc94350012a0b4bd7811ac84148e0d847841a7b`, 22/22 impronte e CRC PASS.
- Cornicione esclusivamente G4 (S05; A06 storico per profilo); inviluppo triangolare nominale, larghezza 1,10 m e altezza 0,90 m, non dimensioni reali accertate. Balcone G1 fronte sud terminale da omologia G2 e RIF (S02 non lo mostra), parapetto da completare. Chiusure sotto terrazza P17–Pa–Pc–Pd; accesso Pd–P28 libero.
- Fasce fronte sud G2–G4: sei sottili residui tamponamento disattivati e conservati, 42/90 campioni occultati prima, 0 dopo. G1 separato per occlusione soletta/balcone; altri prospetti e pilastri ancora da indagare. 2128 geometrie e trasformazioni originali conservate, 17 nuovi solidi chiusi, 2145 oggetti; riapertura Blender PASS. Riserve R65/R64 invariate.
- Prossimo: riscontro visivo, verifica contorno/raccordi cornicione e terrazze, parapetto del nuovo balcone, diagnosi causale fasce/pilastri degli altri fronti. Nessuna modifica portante, CI o spesa. Non ripetere controlli già superati a parità di evidenze.

### R67 — ultima candidata di studio (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7587407802. Completamento architettonico parziale, non approvato. Base R66 conservata.
- Libreria: `/N12_R67_studio.blend`, 1427096 byte, SHA-256 `0bfbed22caf3e3bf241445ff1d6034f3d96fddee6d349c7e1d16a02235502fd3`; `/N12_R67_fascicolo.zip`, 2473351 byte, SHA-256 `9821aa8d40c2b6c96e6de6a137366c1a01e34a0282ea85fc8c785a6ca23402d6`, 34/34 impronte e CRC PASS.
- Parapetto grafico G1 sud: 9 curve omologhe R55 G2; non verifica protezione. Audit 930 facce laterali nominali: tre residui sottili disattivati davanti a P3–P4 G2/G3/G4, RED/GREEN 30 campioni occultati prima, 0 dopo su 45 ravvicinati; altre occlusioni non escluse. 2145 geometrie/trasformazioni originarie conservate, 2154 ID univoci. Cornicione: confronto XY con terrazze positivo nel perimetro numerico, profilo reale e contorno S05 integrale non qualificati. Viste integrali/architettoniche e sezioni diagnostiche nel fascicolo. Muro curvo HOLD, nessuna nuova fonte; riserve R65/R64 invariate.
- Prossimo: riscontro visivo e confronto documentale mirato prima di R68, senza ripetere audit a parità di evidenza. Nessuna modifica portante, CI, spesa o validazione strutturale/esecutiva.

### R68 — ultima candidata di studio (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7588184220. Revisione mirata parziale, non definitiva. Base R67 conservata.
- Libreria: `/N12_R68_studio.blend`, 1441527 byte, SHA-256 `b5c13a8faa8a384b4e4ca3cfcc7684fa377be65e0b67d7371379ce09884bc7dd`; `/N12_R68_fascicolo.zip`, 2312146 byte, SHA-256 `0bc47bfa2a26f96a6456fc05a65ad9e6a51744179fc33a031d559f01c3156e15`, 26/26 impronte e CRC PASS.
- S05 originale quota locale 120 cm, 16 raccordi 45°; variante uniforme 1,20 m e altezza grafica A06 0,88 m, inferiore al parapetto nominale. Sovrapposizioni XY con terrazze 2,697/2,209/1,077 m²: raccordo HOLD. Ovest: 12 tamponamenti ritagliati, nove elementi verificati su 135 campioni ravvicinati: 72 occultazioni da tamponamenti prima, 0 dopo; 7 da solette restano. Nessuna modifica portante.
- Terreno RIF: continuità ovest e nord fino al termine ala sinistra, seminterrato, accesso anteriore libero, uscita garage destra a quota zero riferita (distinguere datum PT da quota accesso locale). Solo schema funzionale; tracciato e quote HOLD, nessun nuovo solido terreno. R54 respinta.
- Prossimo: riscontro visivo, raccordo cornice/terrazze, verifica sporgenze solette e coperture pilastri residue, fonte tracciato terreno. Riserve precedenti invariate; nessuna CI, spesa o validazione strutturale/esecutiva.

### R69 — ultima candidata di studio (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7588800151. Variante grafica non approvata; base R68 conservata.
- Libreria: `/N12_R69_studio.blend`, 1448147 byte, SHA-256 `c5d0fc6d90778f364668403fad233d8ab31ee3cac8482dd9b7af88aebdb1ecee`; `/N12_R69_fascicolo.zip`, 2100876 byte, SHA-256 `8e14dccb0b81bb70851312e1606b9a51167ff6685faba79a013dd6b8c8b32a0e`, 23/23 impronte CRC PASS.
- Tre superfici grafiche terrazze ritagliate sul contorno S05 R68, nove curve parapetto adattate in XY (max 0,254 m), Z invariata; sovrapposizioni XY <0,000002 m² ciascuna dopo riapertura. Non è verifica costruttiva; profilo verticale e posizione effettiva restano in riserva. 2173 geometrie originali conservate, 12 nuovi oggetti, 2185 ID univoci.
- Sette occlusioni residue P9–P17: solette R40 G2/G3 nei 20 cm superiori nominali delle travi; nessun taglio senza evidenza. Terreno HOLD: tracciato non leggibile continuativamente; datum locale uscita garage destro da riconciliare con PT e R42 -3,20 m. Nessuna nuova geometria terreno.
- Prossimo riscontro visivo e sezione reale cornice/parapetto, documentazione sporgenze solette e acquisizione tracciato/quote terreno; non ripetere verifiche a parità di evidenza. Nessuna modifica portante, CI, spesa o validazione strutturale/esecutiva.

### R70 — ultima candidata di studio (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7589263367. Variante grafica non approvata; base R69 conservata.
- Libreria: `/N12_R70_studio.blend`, 1451954 byte, SHA-256 `cc24875ef127eb7999f837291760a815d3fdc0b8f4816e82fe2637ccdb818dce`; `/N12_R70_fascicolo.zip`, 1204399 byte, SHA-256 `629e5be3caa1e07e21c323cd54e3216096b4e106cb0d0ae0f200e1802e29e453`, 20/20 impronte CRC PASS.
- A06 profilo triangolare cavo in variante grafica, contorno e mitre R68/R69 conservati; 2185 geometrie originali invariate, una nuova mesh chiusa, 2186 ID, riapertura PASS. Non spessori materiali accertati.
- S03/S04 e confronto R69 lungo P9–P17: cinque campioni per livello, sporgenze firmate G2 -0,71/+1,56 cm, G3 +4,44/+8,45 cm, non confermate come reali. Nessun taglio di solaio. Terrapieno HOLD, schema R68 conservato e R54 non riattivata.
- Prossimo: riscontro visivo, acquisizione del tracciato terreno con annotazione ortofoto o foto idonee e confronto documentale mirato delle riserve facciate. Non reiterare verifiche in assenza di nuove evidenze. Nessuna modifica portante, CI, spesa o validazione strutturale/esecutiva.

### R73 — ultima candidata di studio (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7592417732. Base R70 conservata; variante grafica non approvata.
- Libreria: `/N12_R73_studio.blend`, 1475462 byte, SHA-256 `d4f820b35136751c895cb1987a983edd7e748498e0f73a4068e68aa5ec494690`; `/N12_R73_fascicolo.zip`, 726616 byte, SHA-256 `0e77628d02141052628fa0acc6b1adbf15cd1267b8d8149145e842ef80c2b4a2`, 15/15 impronte e CRC PASS. RIF annotato in Libreria privata CEW-N12-GEOREF-01.
- Tracciato grafico ovest/nord, curva ingresso degradante fino a zero locale, piazzale da lettura visiva. H=2,2 m nominale riusata R42, non misura; datum locale R42 -3,2 m da confermare. Quattro superfici di studio, 2186 geometrie originarie invariate, 2190 ID univoci, riapertura PASS. R54 non riattivata. Nessun dimensionamento o validazione esecutiva.
- Prossimo riscontro visivo e affinamento morfologico, quote e aiuole da verificare. Riserve R70/R72 invariate. Nessuna nuova acquisizione WMTS, CI, spesa o modifica portante.

### R74 — ultima candidata di studio (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7592581845. Priorità completamento rappresentazione architettonica e morfologica, separata dal dimensionamento. Base R73 conservata.
- Libreria: `/N12_R74_studio.blend`, 1492635 byte, SHA-256 `f4fc18ff4ce3655d182d9e1cc4750f56bd9847c8a78c36f3b330b8889b09be50`; `/N12_R74_fascicolo.zip`, 466547 byte, SHA-256 `02e1215be6e5321eeecc0a87d996d0a315bd51253b897fad309769517a1069a4`, 12/12 impronte e CRC PASS.
- Spessore grafico 30 cm verso il verde, tracciato esterno XY invariato, raccordo curvo a zero. Due porzioni chiuse, semplificazione locale nominale 0,03437 m sul ramo rettilineo presso giunzione. Terreno grafico ritagliato e raccordato. 2190 geometrie originarie conservate; due superfici disattivate, due oggetti nuovi, 2192 ID univoci, riapertura PASS.
- Prossimo riscontro visivo e affinamento della rappresentazione, inclusa triangolazione del terreno. Quote R73 nominali, riserve R70/R72 invariate. Nessuna CI, spesa o modifica portante.

### R75 — ultima candidata di studio (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7592881652. Coordinamento grafico parziale, base R74 conservata.
- Libreria: `/N12_R75_studio.blend`, 1553494 byte, SHA-256 `f6bdc83586d7b495310c7336bb127806c592b545485923683504e24caaa0a0f2`; `/N12_R75_fascicolo.zip`, 1635307 byte, SHA-256 `2ed08dc49210f4ca53ba1b8dec4e5cef00e125f93498abeb4efe621fd9f0579a`, 36/36 impronte e CRC PASS.
- Audit 930 facce, 13950 campioni; 478 occultazioni esterne da tamponamento entro 10 cm; 63 tamponamenti sostituiti da 73 solidi chiusi, 7 gruppi respinti. GREEN: 356/478 risolti, 122 residui. Conteggio esterno target 1954→2310 senza riduzione per faccia. Sei falde con materiale grafico terracotta indicativo, materiali mesh originali preservati; copia del terreno con sola ombreggiatura continua. 2192 geometrie originarie conservate, 74 nuovi oggetti, 2266 ID univoci, riapertura PASS.
- Prossimo: diagnosi selettiva dei 122 residui, poi coordinamento aperture/cornicione; riserve solette R40, tre gruppi aperture R65, profilo R70, quote terreno/aiuola/piazzale, copertura e lucernario ancora aperte. Nessuna CI, spesa o modifica portante.

### R76 — ultima candidata di studio (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7593550239. Coordinamento fotografico parziale, base R75 conservata.
- Libreria: `/N12_R76_studio.blend`, 1558204 byte, SHA-256 `c2702396f04b41b59892427713b837a2a73908a53f277ee51d2b7927c3694281`; `/N12_R76_fascicolo.zip`, 686769 byte, SHA-256 `f0c67b6b5e24a2a568bea919c8353501f848b069e5f8e4fd37635e3ffe7aa2e8`, 17/17 impronte e CRC PASS.
- Recuperate 13 immagini dalla relazione preliminare con allegati: 3 viste giugno 2024, 6 dettagli, 4 tavole, catalogo nel fascicolo. F03: finestra stretta con davanzale, corrispondenza A3-01/P9 inferita; variante nominale 0,65 x 1,20 m e davanzale 0,90 m. 3 serramenti sostituiti, 6 solidi grafici; 2266 geometrie originarie conservate, 2275 ID. Audit 66 aperture, 9 campioni ciascuna: 9→6 aperture con interferenze, 39→30 campioni bloccati, altre 63 immutate; riapertura PASS.
- Prossimo: associazione foto-campate, A3-06/P6 e A3-15/P32, portali/finestra alta F05, continuità fasce e pilastri. Riserve R75 conservate; nessuna CI, spesa o modifica portante.

### R77 — ultima candidata pre-IFC (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7594443748. Priorità: completamento modello IFC, non sviluppo di applicazione autonoma. Base R76 conservata.
- Libreria: `/N12_R77_preIFC.blend`, 1811106 byte, SHA-256 `c30dab5947df0966e96be32fa27f8e1067ff2eeee5c8b15852c8f8568c31bdf4`; `/N12_R77_preIFC_fascicolo.zip`, 152759 byte, SHA-256 `0296b06ad88fb22d44587446785332cce0922232b32db1f5dab661ebaa3731b3`, 8 impronte, CRC PASS.
- 2275 oggetti, 1077 attivi, 1198 archiviati, 6 riferimenti attivi non edilizi esclusi. Proprietà candidate CEW_IFC_* e registro CSV: 165 pilastri, 200 travi/fasce, 58 fondazioni, 414 frammenti di involucro, 123 tratti parapetti, 90 superfici serramenti/vani, 8 falde, 6 solai/terrazze/cornicione, 3 sagome solai R40, 4 sistemazioni esterne. Verificati 22 gruppi A3 x 3 livelli. Geometrie, visibilità, trasformazioni, ID e proprietà precedenti conservati; riapertura PASS.
- Prossimo: aggregazione logica pareti per campata/livello/faccia e associazione vano-parete-serramento; regole cumulative ed eccezioni documentate, esportazione standard e riapertura IFC. IfcOpenShell/Bonsai non individuati localmente; IFC non prodotto. Riserve R75/R76 invariate. Nessuna CI, spesa o modifica geometrica.

### R78 — ultima candidata pre-IFC (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7595088176. Base R77 conservata. Priorità consegna IFC, non sviluppo applicativo.
- Libreria: `/N12_R78_preIFC.blend`, 1865404 byte, SHA-256 `cff6643538c1dda4269aa8f6f580b855da1d18cef61abb38862c09c9d0978fb5`; `/N12_R78_preIFC_fascicolo.zip`, 24032 byte, SHA-256 `6d5fdce683b674f699fd5406e97c9cd133c6573e16e99eff4841cd36b7fab896`, 10/10 impronte e CRC PASS.
- 265/414 frammenti pareti associati a 68 campate candidate mediante sovrapposizione planimetrica con fasce travi, orientamento e soglie conservative; 53/90 aperture associate in via candidata. Eccezioni nel fascicolo. 2275 firme geometriche, visibilità, trasformazioni, raccolte invariate; 414+90 record verificati alla riapertura. Nessuna relazione IFC definitiva o fusione geometrica.
- RIF nuove foto: prospetto anteriore e angolo destro; conservare riseghe reali del cornicione, compatibili con raccordi a 45°. S05/R70 presentano già rientranze; ulteriori posizione/profondità non accertate. Foto in Libreria privata. Nessuna modifica geometrica.
- Prossimo: risolvere eccezioni rientri, mansarda e frammenti multi-campata; consolidare relazioni parete-vano-serramento; acquisire esportatore standard. IfcOpenShell/Bonsai non individuati localmente, IFC non prodotto. Nessuna CI, spesa o modifica portante.

### R79 — ultima candidata pre-IFC (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7595830756. Base R78 conservata; priorità consegna IFC, non sviluppo applicativo.
- Libreria: `/N12_R79_preIFC.blend`, 1884088 byte, SHA-256 `550cd2fa05a066af3174a729ddf03647419a27e4aff6756a4a2811ba140ebc64`; `/N12_R79_preIFC_fascicolo.zip`, 323584 byte, SHA-256 `74f3bc206f5ef3f0bf4bee5515fac3bd503574924d5f92a33135e8fe848670cc`, 11/11 impronte e CRC PASS.
- Regole cumulative: impilamento, unione multicampata, pannelli R53 e facce R65. 332/414 frammenti, 119 aggregazioni candidate, 72/90 aperture associate. Residui 82 e 18. Payload 1071 oggetti, 29212 triangoli, 123 curve valutate a mesh; 822 mesh a incidenza degli spigoli due, 249 aperte o non manifold; tre riferimenti R40 non promuovere a solai definitivi. Riapertura: 2275 firme geometriche, 504 assegnazioni, 1071 mesh riprodotte esattamente.
- IfcOpenShell e Isodate assenti localmente; trasferimento diretto fallito. Candidato offline ifc-dependency-candidate.yml nel fascicolo: acquisizione esclusivamente pacchetti pubblici IfcOpenShell 0.8.5 e Isodate 0.7.2 per CPython 3.13, SHA256 ufficiali, Ubuntu 24.04, timeout 4 min, nessun dato N12. YAML/bash PASS; non applicato, non eseguito. Prossimo: autorizzazione pertinente per un solo run pubblico standard gratuito, poi qualificazione locale IFC4 ed esportazione. Nessuna CI, spesa o modifica geometrica; IFC non prodotto.

### R80 — primo IFC4 di studio (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7598265027. Acquisizione autorizzata unica: run pubblico https://github.com/antoniocorsano-boop/N12/actions/runs/48630408502 SUCCESS, nessun dato edificio trasferito. IfcOpenShell 0.8.5 e Isodate 0.7.2 installati offline, CPython 3.13.
- Libreria: `/N12_R80_studio.ifc`, 4382065 byte, SHA-256 `a0c771284856fc9a8d852ea4d63dd770ef7b8f55f473366072e7b0549e0b1351`; `/N12_R80_IFC_fascicolo.zip`, 722038 byte, SHA-256 `cfbb2c368859f10bba2e139e649e412d162fe0c7313f7beca4d5d93b5b83aa02`, 5/5 impronte e CRC PASS.
- Dipendenze originali: `/Civil Existing Workflow/CEW_IFC_DEPENDENCIES_R79.zip`, 42703988 byte, SHA-256 `b2e51a12e9cf6e82cacd4e2c9b5570e826f819a93546065f6dc80c882b26da9c`, CRC e due SHA wheel PASS. Riusare senza nuova rete o CI.
- 1068 elementi IFC4, 28688 triangoli, 192 gruppi di selezione (119 campate candidate), 5 livelli nominali; 3 riferimenti diagnostici R40 esclusi, Blender R79 preservato. Riapertura, coordinate, triangoli, trasformazioni 1068/1068 PASS; verifica schema senza regole EXPRESS 0 segnalazioni; lettura motore geometrico 1068/1068 e ingombri entro 1e-5 m numerici.
- Riserve: 140 proxy di classi alternative/non definite e vani non confermati; 195 elementi senza livello assegnato (contenuti nell'edificio); 249 mesh aperte/non manifold; colori 603 elementi. 332/414 pareti e 72/90 aperture con associazione candidata, nessuna relazione IfcRelVoidsElement/IfcRelFillsElement definitiva. Nessuna nuova geometria o fusione, riserve R75-R79 invariate.
- Prossimo: risolvere semanticamente proxy, livelli e host; verificare resa in visualizzatore; consolidare cornicione, aperture, solette, terreno. IFC utilizzabile per consultazione di studio, non definitivo o esecutivo. Nessun secondo run o modifica portante; costo aggiuntivo non previsto sul runner pubblico standard, consuntivo non verificato.

### R81 — IFC4, primo lotto semantico BIM-01/02 (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7599160043. Base R80 conservata; fonte geometrica R79 invariata + regole semantiche R81 nel fascicolo. Riusato CEW-BIM-RECOVERY-01, 1749/1749 impronte e smoke isolato PASS. Nessuna nuova installazione.
- Libreria: `/N12_R81_studio.ifc`, 4654181 byte, SHA-256 `a2e5dd19fd50da61af7285fdd5bf9ad70b06518da4ab91eb058ffdc398573f1f`; `/N12_R81_IFC_fascicolo.zip`, 935129 byte, SHA-256 `566014f328c2ef873a7d57d7deef143f4059b6059e6fe7feac069d12a193ef73`, 14/14 impronte e CRC PASS. Riprodurre con run_R81.py e semantic_rules.py del fascicolo (LEGGIMI.md), non con il solo esportatore storico R80.
- 76 proxy riclassificati secondo configurazione nominale (32 finestre, 44 porte/porte-finestre), 137 elementi associati a livelli nominali; 1006 nei piani, 58 fondazioni nell'edificio, 4 elementi nel sito. 64 proxy residui: 58 fondazioni, 2 inviluppi vani garage, 3 superfici grafiche terrazze, 1 cornicione. 194 gruppi; 191 gruppi precedenti immutati, 1 gruppo riserva aggiornato, 2 aggiunti.
- Audit R80/R81: 1068/1068 GUID, mesh e placement invariati, 76 variazioni di classe, 137 contenimento, zero variazioni geometriche, zero elementi aggiunti/rimossi; provenienze/nomi/tag e colori preservati salvo motivazioni aggiornate; lettura geometrica 1068/1068, schema base 0 segnalazioni senza EXPRESS; 8 controlli su esempi e casi negativi PASS. Riscontro visivo interattivo non effettuato.
- Prossimo BIM-03: consolidare host parete-vano-serramento per gruppi su evidenza sufficiente. 249 mesh aperte/irregolari, 332/414 pareti e 72/90 aperture candidate ereditate, nessuna relazione IFC di vuoto/riempimento ancora prodotta. Riserve architettoniche precedenti invariate; nessuna CI, spesa aggiuntiva o modifica geometrica/portante.

### CEW-COMPLETEZZA-01 — audit struttura e distribuzione (10 dicembre 2026)
- Verbale: https://github.com/antoniocorsano-boop/N12/issues/196#issuecomment-7599491136. Libreria `/Civil Existing Workflow/CEW_COMPLETEZZA_01.zip`, 461093 byte, SHA-256 `c3d6fa434ffc61ea9b3a41676556917aab284c053796a2a1c451178bc57cd57d`, 11/11 impronte e CRC PASS. Matrice 10 famiglie, audit riutilizzabile, riscontri fotografici delle tavole, manifesto; corpus 18/18 impronte e dimensioni PASS. R81 e master R79 invariati.
- A01–A04 e A06 storiche: vano scala centrale, rampe contrapposte, pianerottoli intermedi; quattro successioni interpiano in A06, non conferma dello stato attuale. S01–S06 e S07 riesaminate. Riapertura IFC R81: 165 Column, 200 Beam, 58 fondazioni proxy, 10 Slab (8 falde, sagoma storica G4, balcone G1); 0 Stair/StairFlight, nessuna scala/rampa/pianerottolo nominata. Sagome diagnostiche G1–G3 R40 escluse.
- Prossimo: ripristinare Blender da archivio TRAMA (binario non presente nella directory locale esaminata, avvio non eseguito), riconciliare vano scala e contorni impalcati/balconi con il master e le fonti, quindi rappresentazione di studio e collaudo IFC cumulativo. Non dedurre quote costruttive o promuovere R40 a geometria accertata. Mantenere distinti stati di evidenza. Nessuna CI, spesa o modifica geometrica.

## 5. Vincoli tecnici e di evidenza
- Stati DOC, MIS, RIF, INF, INC, ND secondo README. Una provenienza, un modello geometrico o una concordanza nominale non equivalgono a una misura in opera.
- La sezione architettonica storica non rappresenta lo stato reale; il modulo nominale 300+20 cm (320 cm) è un riscontro storico, non una conferma di quota posa fondazioni, garage, finiture o mansarda reale. Non modificare la configurazione reale già acquisita sulla base di quella sezione.
- Preservare geometrie, trasformazioni, raccolte, visibilità, originali, ipotesi e riserve; nuove correzioni soltanto su evidenza pertinente e con motivazione. Alternative non risolte restano riconoscibili e separate.
- La qualificazione digitale non è verifica della sicurezza strutturale, validazione professionale dello stato reale o autorizzazione a interventi edilizi. Tali attività restano distinte.
- Preferire strumenti locali qualificati e riutilizzabili, prove causali RED/GREEN ove pertinenti, controlli contrattuali, analisi regressioni, lavorazioni unitarie. Non reiterare una prova fallita senza diagnosi.
- Budget aggiuntivo zero. Nessuna GitHub Action, spesa, pubblicazione, modifica applicativa, merge o deroga ai controlli senza autorizzazione pertinente. Non inviare materiali riservati a repository pubblici, runner pubblici o servizi terzi. Non inserire credenziali, indirizzi, dati personali o link di accesso segreti in Git. Questo file contiene soltanto riferimenti operativi ai depositi autorizzati.
- Revisione indipendente secondo i mandati vigenti; usare Codex quando disponibile e autorizzato. L'indisponibilità di un fornitore non rende positiva una revisione non effettuata.

## 6. Chiusura e passaggio di consegne
Ogni lotto deve concludersi con una registrazione verificabile: revisione, base e SHA-256, perimetro, controlli nuovi/riutilizzati, esiti PASS/FAIL/HOLD motivati, anomalie e cause, riserve, artefatti e percorsi di recupero, stato autorizzativo, prossimo intervento. Se la chat si interrompe, la ripresa deve essere possibile a partire da questo file e #196, senza memoria implicita della conversazione. Non dichiarare eseguito ciò che non è verificabile.
