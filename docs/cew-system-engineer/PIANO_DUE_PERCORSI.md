# CEW-SYSTEM-ENGINEER-01 — Piano esecutivo a due percorsi, con traguardi verificabili
Stato: **BASELINE_PLAN / WIP_CODE=1** · data 2026-12-04 · issue #196 · PR attuale #187.

## Risultato finale e criterio minimo
Prodotto per il tecnico: caricamento del fascicolo, lettura assistita delle viste e generazione di un grafo 3D dell'edificio da nodi e connessioni con provenienza, scarti, decisioni e possibilità di tornare su ogni elemento dell'originale. Il primo **traguardo obbligatorio** è almeno un *nodo X,Y,Z completo e documentato* con incroci in entrambe le direzioni planimetriche e quota Z ricavata da fonte primaria. Non costruire finte Z o modelli globali per anticiparlo.

## Percorso A — modello e orchestrazione
| Lotto | Risultato concreto | Cancello |
| --- | --- | --- |
| A0 — Inventario | Elenco strumenti CAL/CROSS qualificati, input/output, prerequisiti, documenti sorgente, stati e buchi | Nessun componente duplicato; baseline e SHA |
| A1 — Orchestrazione controllata | Router esistente esteso con registro strumenti e stato di avanzamento per documento, errori `EVIDENCE_REQUIRED/HOLD`, ricevute | Test RED/GREEN, nessun bypass di gate |
| A2 — Incrocio planimetrico X-Y | Due famiglie indipendenti di assi registrate nel medesimo riferimento locale; nodi planimetrici per pilastro | Verifica visiva, scarti, holdout, identità unica |
| A3 — Collegamento fra tavole | Stesso elemento/asse riconciliato tra piante, sezioni, fondazioni, elevazioni; trasformazioni e distorsioni esplicite | Fallimento controllato per conflitti e fonti mancanti |
| A4 — Recupero livelli Z | Registro quote verticali da sezioni, disegni di livello e documenti originari; distinzioni quota assoluta/relativa | `Z=ND` per dati mancanti; divieto di estrusione arbitraria |
| A5 — Primo nodo XYZ | Contratto del nodo, triangolazione X/Y/Z, immagine 3D di prova con richiamo alla fonte | Prove incrociate sulle tre direzioni e decisione umana esplicita |
| A6 — Grafo e M0-G | Connessioni documentate tra nodi (pilastri, travi, impalcati), coerenza tra quote e livelli | Nessuna connessione ipotetica promossa, collaudo indipendente |

## Percorso B — lavoro del tecnico
| Lotto | Risultato concreto | Cancello |
| --- | --- | --- |
| B0 — Percorso di verifica | Una schermata campione sul disegno: originale, sovrapposizioni, dettaglio, conferma o rettifica | Test di comprensibilità su dispositivo mobile, niente tabella obbligatoria |
| B1 — Revisione geografica sulla tavola | Selezione e zoom della tacca, asse, quota e colonna con fonte visibile | Originale non alterato; annullamento della modifica |
| B2 — Revisione tra viste | Dal pilastro/nodo passaggio a tutte le tavole che lo attestano | Identificatori stabili e segnalazione conflitti |
| B3 — Navigazione del nodo 3D | Nodi selezionabili nel modello, provenienza e valori mancanti a vista | Nessun nodo qualifica fittizia |
| B4 — Persistenza e fascicolo | Salvataggio locale, cronologia decisioni, esportazione di evidenze, ripristino | Verifica privacy, integrità, continuità fra sessioni |
| B5 — Collaudo beta riservato | Percorsi guidati su tavole note e tavole non usate per costruire le regole | Valutazioni del professionista documentate; nessuna distribuzione prematura |

## Ordine effettivo di rilascio
**P0 (adesso):** documenti di indirizzo e contratto del nodo; congelamento del quadro CAL/CROSS; issue permanente.  
**P1 (prossimo lotto implementativo):** `CEW-XYZ-00`: inventario *reale* di quote Z e identità tra elaborati; contemporaneamente disegno di una sola vista utente B0, senza aprire un secondo ramo implementativo.  
**P2:** integrare acquisizione assi X/Y e loro corrispondenza su due viste, con un caso pilota e prove negative.  
**P3:** acquisire quota Z primaria; solo allora produrre un nodo XYZ.  
**P4:** collegare pochi nodi e mostrarli nella vista 3D contestuale con rimando all'originale.  
**P5:** ampliare al grafo dell'edificio e qualificare su sorgenti indipendenti.

## Unità di esecuzione (vincoli operativi)
- **Un solo WIP implementativo** (PR #187 finché resta candidato); due filoni descrittivi possono evolvere in parallelo ma niente rami concorrenti sullo stesso codice.
- Prima riuso → diagnosi → test causale RED → correzione GREEN → regressioni locali → revisione indipendente → un solo candidato cumulativo → qualificazione remota mirata.
- Non rilanciare CI fallite senza diagnosi; controllare branch e exact SHA prima di ogni scrittura.
- Per ogni lotto produrre `source SHA + tool IDs/versioni + INPUT/OUTPUT + test log + evidenza visiva + decisioni umane + stato HOLD/PASS`.
- Backup locale riproducibile con manifest SHA-256 e copia in Libreria; repository è memoria tecnica, chat non è deposito unico.
- Vietare nuove dipendenze/servizi a pagamento finché un'alternativa locale gratuita è praticabile.
- Nessuna promozione di dato strutturale sulla base di somiglianza, simmetria, OCR o modello generativo.

## Indicatori basati su fatti
- Rapporto di documenti primari con hash e pagina verificati.
- Relazioni con valore validato **e** estremi tracciati (non solo OCR).
- Intersezioni nelle direzioni X e Y con univocità d'identità.
- Quote Z realmente documentate vs `ND`.
- Nodi XYZ completi e documentati vs candidati HOLD.
- Decisioni professionali richieste e completate, scarti geometrici per vista e casi conflittuali.
- Tasso PASS su tavole **non usate** nel caso pilota; regressioni ed errori del router.
Non usare un punteggio sintetico di «percentuale edificio ricostruito» se manca una definizione del denominatore.

## Problemi aperti (non cancellabili da buone visualizzazioni)
- `M0G-002`: quote Z definitive non congelate.
- CAL/CROSS: cinque relazioni planimetriche pilota con valore e interpretazione visiva confermati, senza ancore metriche abilitate.
- Lungo asse 18–19: HOLD per scarto 12,0651 px al pilastro 18, soglia diagnostica precedente 10 px.
- Fascicolo di signoff ingegneristico: cinque decisioni ancora PENDING; conferma di leggibilità/incrocio non equivale a validazione del modello.
- Identità fra tavole, origini di riferimento, connessioni e distorsione da scansione ancora da validare.

## Criterio di arresto
Fermare un lotto quando le evidenze sono insufficienti; documentare con precisione perché, quale sorgente occorre e quale strumento potrebbe colmare il vuoto. Non produrre più iterazioni ridondanti sullo stesso HOLD in assenza di nuova evidenza.

## Punto di ripresa
Issue #196 → questo piano → `docs/cew-system-engineer/NODE3D_CONTRACT_v1.json` → `docs/PROTOCOLLO_CANONICO.md` e `docs/REGISTRO_MASTER.md` → checkpoint CAL/CROSS su PR #187 → lotto P1 CEW-XYZ-00. Aggiornare sempre la issue e la sezione «stato corrente» del piano con candidato, risultati, blocchi, decisioni e prossimo passo.
