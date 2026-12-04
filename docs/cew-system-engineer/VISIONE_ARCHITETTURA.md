# CEW-SYSTEM-ENGINEER-01 — Carta di prodotto e architettura
Stato: **DESIGN_CAPTURED / NO_PRODUCTION_PROMOTION** · data 2026-12-04  
Piano permanente: [issue #196](https://github.com/antoniocorsano-boop/N12/issues/196). Lavorazione implementativa attiva: PR #187 (draft); documento di indirizzo, **nessun secondo ramo**.

## Visione
L'applicazione assiste il professionista nella lettura e riconciliazione di elaborati strutturali esistenti, spesso disegnati a mano con tecnigrafo e poi acquisiti tramite scansione. Deve costruire *e spiegare* un modello di nodi e connessioni dell'intero organismo edilizio. L'originale resta sempre recuperabile; l'interpretazione è un livello distinto, reversibile, verificabile e correggibile.

L'interfaccia primaria è il **disegno**: il tecnico tocca un elemento e vede origine, quote, assi prolungati, incroci, fonti incrociate, scarti, ambiguità e azioni di conferma. Nessuna tabella è la condizione ordinaria per comprendere un risultato grafico.

## Principi di prodotto
1. Un unico motore di evidenze, due percorsi coordinati (riconoscimento/modello e ambiente professionale).
2. Strumenti piccoli, qualificabili, richiamabili in base alla fase tramite un **orchestratore di strumenti**, non un modello opaco che produce direttamente geometria.
3. Ogni esito indica con quali strumenti e fonti è stato ottenuto; l'assenza di evidenza resta `ND`, mai inventata.
4. Distinguere *corrispondenza visiva professionale*, *stabilità diagnostica*, *precisione metrica* e *validazione ingegneristica*: non sono sinonimi.
5. Presentare al tecnico solo i punti effettivamente ambigui o conflittuali; conservere le sue decisioni e non riproporre ciò che è già validato.
6. Nessun costo obbligatorio per infrastruttura o licenze: favorire ambiente locale, archivi riproducibili, dati sul dispositivo e componenti liberi dove compatibili.
7. Riutilizzare senza duplicazione CEW-CAL-01, CEW-CROSS-01/02/03/04, grammatica dei disegni e router esistente. Preservare i vincoli dell'issue #154 sulla memoria e sulle capacità di orchestrazione.
8. Differenziare *stato degli elaborati originali*, *osservazioni*, *ipotesi*, *revisioni*, *dato canonico* e *geometria 3D*.

## Percorso A — Motore tecnico e modello tridimensionale
Sorgente primaria -> impronta/hash e pagine -> riconoscimento tipi di vista (pianta/elevazione/sezione/dettaglio) -> elementi/quote/numerazioni -> assi, direzioni e tacche -> incroci e catene -> **identità trasversale fra elaborati** -> sistemi di coordinate locali per vista -> relazioni X e Y -> identificazione livello e quota Z primaria -> candidati nodo XYZ -> topologia trave/pilastro/solaio/fondazioni -> qualifica M0-G.

La presenza di più quote in una direzione non equivale a X+Y. Le quote Z non si ricavano dai segmenti di pianta. Per arrivare a nodi globali occorrono due direzioni indipendenti in pianta, il livello verticale e almeno un collegamento verificabile tra le viste.

## Percorso B — Ambiente di lavoro del tecnico
- Importazione e fascicolazione documenti, originali immutabili, confronto versioni e duplicati.
- Tavola originale visibile e ingrandibile, sovrapposizioni attivabili: pilastri, assi, tacche, quote, prolungamenti, intersezioni e incertezze.
- Selezione di un elemento con il dito o il puntatore -> scheda contestuale leggibile; conferma/rettifica con gesti semplici; nessun passaggio obbligato per tabelle.
- Collegamento diretto tra nodo 3D e regioni sorgenti in tutte le tavole che lo documentano.
- Stati `CONFERMATO`, `DA_VERIFICARE`, `CONFLITTO`, `NON_DETERMINATO`, con motivo e evidenza; le correzioni restano revisionabili.
- Persistenza locale, backup con integrità, esportazione controllata del fascicolo e modalità senza rete per documenti riservati.
- Distinzione tra «confermo la lettura» e «autorizzo ad usare il dato per un modello/verifica»: non raccogliere un consenso generico come approvazione ingegneristica.

## Tipologia degli strumenti
- `source.inspect`: verifica documentale e individuazione vista/scala/rotazione.
- `drawing.grammar`: simboli, cartigli, linee, sezioni, annotazioni; riuso grammatica qualificata.
- `dimension.read` e `dimension.chain`: OCR orientato, valore e tacche, relazione documentata.
- `axis.observe`, `axis.cross`, `axis.direction`: tratti d'asse, prolungamenti, intersezioni e diagnostica.
- **Da implementare**: `view.register` (registrazione spaziale fra tavole), `level.resolve` (livelli/Z), `node.candidate` (incrocio X-Y-Z), `topology.link` (connessioni documentate), `professional.review` (ricevuta di conferma).
Gli strumenti sono versionati, producono input/output strutturati e ricevute; il selettore non può saltare i gate mancanti.

## Disegni manuali, scansioni e incertezza
Le tavole possono presentare imprecisioni di tracciamento, spessori, lievi disallineamenti, inclinazioni, deformazioni di scansione, differenze di scala e orientamenti. Non assumere una geometria perfetta perché i segni *sembrano* allineati.
- Conservare sempre il pixel originale e le coordinate di ogni osservazione.
- Cercare prima registrazione rigida/affine robusta con punti indipendenti e *holdout* fuori dall'adattamento; ammettere distorsioni locali solo con evidenza sufficiente, modello reversibile e limiti documentati.
- Distinguere errore di riconoscimento, tolleranza grafica, distorsione da scansione e contraddizione documentale.
- Calcolare residui per regione e lunghezza del prolungamento; mai aumentare automaticamente la tolleranza per ottenere un PASS.
- Per la quota 4,05 m (pilastri 18–19) la lettura professionale è corretta ma lo scarto della direzione dell'asse 18 supera il cancello diagnostico: non correggere la tavola né attribuire alla relazione una precisione non verificata.

## Modello strutturale finale
L'unità base non è l'immagine del pilastro, ma il **nodo strutturale attestato**, che mette in relazione identità pilastro, assi planimetrici X/Y, livello verticale Z, regioni documentali e connessioni. Le carpeterie, sezioni e telai sono proiezioni dello stesso organismo, non edifici indipendenti.

La sequenza resta `M0-G → M0-S → M0-A → M0-M → M0-L → M0-V → M1 → M2`, secondo il Protocollo canonico N12. Questa carta si concentra sul raggiungimento verificabile di M0-G, non anticipa le successive verifiche strutturali.

## Rischio primario da evitare
Creare una ricca interfaccia e molti riconoscitori senza un nodo XYZ riproducibile, oppure ottenere un vistoso modello 3D da coordinate storiche/non documentate. La misura del progresso è il numero di **nodi 3D con tutte le evidenze necessarie e gate espliciti**, non il numero di moduli o di schermate.
