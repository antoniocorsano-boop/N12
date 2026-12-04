# CEW-NODE-01 — Ingegneria della soluzione: obiettivo modello 3D

**Obiettivo di sistema:** ottenere un modello tridimensionale **documentato** dell'intero organismo strutturale, costruito per nodi e collegamenti e verificabile sulle sorgenti originali. Il primo traguardo deve essere **un nodo XYZ reale**, non un'immagine 3D derivata da ipotesi o da estrusione.

## Scomposizione funzionale e strumenti (riusare prima di sviluppare)

| Blocco | Domanda ingegneristica | Motore / strumento riusato | Uscita verificabile | Stato | Gate |
| --- | --- | --- | --- | --- | --- |
| F0: sorgenti | Quale documento/versione/pagina originale? | PDF qualificati, registro SHA, CEW-XYZ-01 | Source/Page/ROI e SHA | Parziale | Sorgente verificata |
| F1: grammatica | Quali segni sono pilastri, assi, travi, quote? | CEW-B01, COL01/COL03C, OpenCV, OCR qualificato | osservazioni tipizzate | Parziale | distinzione sezione / interasse |
| F2: interassi | Quali catene/assi/incroci sono documentati? | CEW-CAL e CROSS-01/02/03/04 | arco documentale con scala di fonte | Cinque casi pilota | origine + residuo + revisione |
| F3: topologia | Come sono connessi i pilastri in ogni pianta? | **CEW-NODE-01** grafo deterministico, eventuale NetworkX come proiezione | nodi candidata/archi senza coordinate inventate | **Implementato nel pilota** | nessuna fusione tra tavole |
| F4: X/Y | Dove si incontrano due famiglie indipendenti di assi? | kernel incroci CEW-CROSS + registrazione planimetrica da qualificare | candidato (X,Y) con sistema di riferimento | Non qualificato | due direzioni indipendenti + holdout |
| F5: identità 3D | Il pilastro in due tavole è lo stesso e a quale livello? | riuso COL03C + evidenze di sezioni/carpenterie/abaco come solo indice | relazione pilastro-livello con fonte | Non qualificato | conflitto → HOLD |
| F6: Z | Qual è la quota altimetrica del livello e quale datum? | acquisizione PDF/quote originale, CEW-XYZ01 audit | valore Z/documento/datum o ND | **ND** | Z non dedotta da pianta/abaco |
| F7: modello 3D | Esistono X,Y,Z e identità autoritative? | contratto NODE3D, geometria parametrica via build123d/OCP qualificati nel Master | nodo XYZ e oggetti geometrici reversibili | Non realizzato | tre coordinate e provenienza complete |
| F8: applicazione | Come il tecnico vede, verifica e corregge? | visualizzatore CEW esistente, sovrapposizioni CROSS | pilastro 32 selezionabile con due quote e stato Z | Specifica B0 | nessun viewer nuovo |
| F9: collaudo | Il modello è corretto anche fuori dal caso di prova? | suite regressioni, set di tavole escluso dall'addestramento, revisione indipendente | evidenze di prova e accettazione | Da eseguire | niente fusione/pubblicazione anticipata |

## Unità di sviluppo e criteri non negoziabili
1. **Taglio reale T1 (ora):** pilastri TAV-02S 31–32–33 con due relazioni (6,25 e 4,95 m), identità circoscritte alla tavola, traccia immutabile. Il grafo non è già un nodo tridimensionale: `Z=ND`, X/Y globali=ND.
2. **T2 / primo nodo XYZ:** prima fonte Z con datum e livello verificati; due direzioni planimetriche distinte; identità del pilastro verificata tra fonti. Qualsiasi mancanza blocca la promozione.
3. **T3 / connessioni:** travi, impalcati e pilastri con quote e relazioni di estremità documentate, senza inferenza per semplice vicinanza.
4. **T4 / modello generale:** estensione soltanto dopo collaudo indipendente del taglio dimostrativo e del visualizzatore del tecnico.

**Anti-deriva:** una sola candidatura WIP=1; diagnosi prima dei rifacimenti; test locali RED/GREEN; riuso dei motori CEW anziché riscriverli; aggiornamento del piano permanente #196; nessuna CI manualmente rilanciata. Un lotto deve consegnare un fatto nuovo o un impedimento causale. Il rapporto 0,618 di convergenza guida il restringimento delle questioni, non riduce la copertura di sicurezza.

## Dati numerici nel primo grafo
Le cinque quote appartengono a **relazioni della stessa tavola**; non definiscono né coordinate globali né la direzione X/Y nella stessa base. Per TAV-02S il pilastro 32 ha due archi incidenti: SG-T02-02 con 31 e SG-T02-01 con 33. La somma 11,20 m della catena è un controllo aritmetico documentale, non una coordinata Z.

## Limiti verificati
Il grafo è costruito da un *sottoinsieme testuale congelato* dell'originale `CEW_CAL01_DOCUMENTED_AXIS_RECONCILIATION_v2.json` (blob Git `0cc6ca1dc3be4c9a18c692c47dbe96827feb9c52`); NON è una nuova fonte canonica. All'integrazione nel processo esecutivo deve ricevere direttamente il registro del repository con provenienza verificata e rifiutare i conflitti. I test su questo sottoinsieme confermano le regole del componente, non dimostrano il modello 3D né la generalizzabilità su altri edifici.