# CEW-WORKFLOW-REFERENCE-01 — Quadro di riferimento

**Versione 1.1 — 10 dicembre 2026.** Quadro operativo evolutivo del Civil Existing Workflow (CEW), derivato dall'esperienza pilota N12. Non costituisce attestazione di completezza né validazione professionale del modello.

## Architettura della filiera

```mermaid
flowchart TD
    A["01 · Acquisizione delle fonti<br/>Tavole, fotografie, rilievi, ortofoto"]
    B["02 · Riconciliazione documentale<br/>Provenienza, attendibilità, dati canonici"]
    C["03 · Ricostruzione geometrica<br/>Struttura, involucro, terreno · Blender"]
    D["04 · Modello informativo BIM<br/>Classi, livelli, relazioni · IFC"]
    E["05 · Qualificazione digitale<br/>Topologia, completezza, regressioni"]
    F{"Esito del lotto"}
    G["06 · Consultazione interattiva<br/>Selezione, sezioni, proprietà"]
    H["07 · Modello analitico<br/>Schemi FEM e parametri verificati"]
    I["08 · Analisi ingegneristica<br/>Verifiche professionali"]
    J["09 · Gestione dell'edificio<br/>Interventi, manutenzione, fascicolo"]
    K["Patrimonio permanente CEW<br/>Regole, strumenti, versioni, evidenze, recupero"]
    A --> B --> C --> D --> E --> F
    F -->|"Correzione motivata"| C
    F -->|"Integrazione evidenze"| B
    F -->|"Consolidato per lo scopo"| G
    G --> H --> I --> J
    G -. "Riscontro visivo" .-> E
    K -.-> A
    K -.-> D
    K -.-> E
    K -.-> J
    classDef practiced fill:#dcefe4,stroke:#376c4a,color:#143923;
    classDef ongoing fill:#fff0d6,stroke:#a36a18,color:#573507;
    classDef pending fill:#e9eef5,stroke:#65758a,color:#26374b;
    classDef infra fill:#e2e8fa,stroke:#4a619e,color:#243760;
    class A,B practiced;
    class C,D,E,F ongoing;
    class G,H,I,J pending;
    class K infra;
```

**Legenda:** verde = capacità sperimentata; ambra = capacità in consolidamento o parzialmente operativa; grigio-azzurro = da qualificare o fase successiva. Le frecce descrivono dipendenze operative, non un automatismo di approvazione.

## Responsabilità e prodotti

| Fase | Prodotto atteso | Stato al 10 dicembre 2026 |
| --- | --- | --- |
| 01 Acquisizione | Corpus originale, inventario fonti, riferimenti | Sperimentata; acquisizioni cartografiche ancora in riserva |
| 02 Riconciliazione | Dati canonici con provenienza e stato DOC/MIS/RIF/INF/INC/ND | Sperimentata; riserve documentate |
| 03 Geometria | Master Blender e regole per famiglie | In consolidamento |
| 04 BIM | IFC versionato con geometria e semantica | Primo IFC4 R80 prodotto e riaperto; da consolidare |
| 05 Qualificazione | Rapporti locali, confronti, evidenze e riserve | Parzialmente operativa; controlli ulteriori necessari |
| 06 Consultazione | Visualizzatore con selezione e riscontro visivo | Da qualificare, riusando componenti disponibili |
| 07 Modello analitico | Schemi FEM e parametri con fonti accertate | Da consolidare; non derivare automaticamente un modello di calcolo dal solo IFC |
| 08 Analisi | Verifiche e valutazioni professionali | Fase successiva |
| 09 Gestione | Documentazione e scenari di intervento/manutenzione | Fase successiva |

## Ruoli nell'ecosistema

- **CEW:** metodo, regole, procedure riproducibili, qualificazione e patrimonio riutilizzabile.
- **N12:** caso pilota e patrimonio informativo specifico; fonti riservate in depositi autorizzati.
- **TRAMA–Atlas:** capacità tecnologiche condivise e visualizzazione; riuso di risorse qualificate, senza imporre nuovi sviluppi applicativi.

## Ciclo di lavorazione locale

```mermaid
flowchart LR
    A["Master Blender + regole versionate"] --> B["Lotto coerente"]
    B --> C["Controlli locali selettivi"]
    C --> D["IFC temporaneo"]
    D --> E["Audit e confronto GUID"]
    E --> F["Riscontro visivo"]
    F --> G{"Esito"}
    G -->|"Anomalia"| B
    G -->|"Consolidato"| H["Candidato IFC + fascicolo"]
    H --> I["Libreria + piano #196 + AGENTS.md"]
```

Fonte canonica geometrica: master Blender e regole semantiche versionate. IFC derivato. Le correzioni semantiche approvate rientrano nella fonte o nelle regole. Conservare identificativi, originali e motivazioni delle differenze. Non archiviare ogni esportazione temporanea; conservare i candidati consolidati, gli esiti e le riserve.

### Aggiornamenti incrementali: principio permanente

Il modello precedente resta integro. Prima di ogni lotto si dichiarano gli identificativi e i campi da modificare, le aggiunte/rimozioni e la base. Gli elementi direttamente interessati sono aggiornati selettivamente; quelli correlati vengono controllati senza autorizzazione implicita a modificarli; gli altri sono protetti dal confronto delle regressioni. Il salvataggio IFC può riscrivere il file ma non richiede la rigenerazione delle geometrie.

Il controllo CEW-INCREMENTAL-01, referenziato in AGENTS.md, integra l'audit IFC esistente. Relazioni effettive, gruppi candidati e vicinanza geometrica costituiscono un primo perimetro di controllo, non un grafo esaustivo. Restano obbligatori i controlli di lotto, il riscontro visivo, l'audit e la conservazione del candidato consolidato. Nessuna nuova installazione, servizio o CI per il collaudo ordinario.

## Continuità operativa

- Entrata obbligatoria: [AGENTS.md](../AGENTS.md), [README](../README.md), [piano permanente N12](https://github.com/antoniocorsano-boop/N12/issues/196).
- Ambiente Blender: archivio TRAMA già censito; verifica effettiva dell'avvio al recupero.
- Ambiente IFC: CEW-BIM-RECOVERY-01, snapshot isolato con manifesto e procedure; rigenerazione R80 verificata. Richiede sistema Linux e CPython compatibili; non contiene sistema operativo/interprete. Nessuna reinstallazione globale o nuova acquisizione a parità di ambiente.
- Nessuna nuova spesa o CI per il collaudo ordinario. Separare dati riservati da software pubblico.
- Ad ogni lotto: aggiornare evidenze, stato effettivo, checkpoint e prossimo passo. Questo quadro cambia soltanto per decisioni architetturali motivate; lo stato operativo dettagliato resta nel piano #196.

## Priorità attuale: completamento IFC N12

R80: 1.068 elementi, 140 proxy, 195 elementi contenuti nell'edificio senza piano, 249 mesh aperte o irregolari (da distinguere dalle superfici intenzionali). Relazioni definitive parete-vano-serramento ancora da consolidare. Riserve architettoniche precedenti mantenute.

Lotti: BIM-01 classificazioni; BIM-02 livelli; BIM-03 relazioni; BIM-04 topologia; BIM-05 incongruenze architettoniche; BIM-06 collaudo cumulativo e visualizzazione. Non sviluppare un'applicazione autonoma come prerequisito. Ogni capacità generalizzata deve derivare da necessità effettive e da lavorazioni qualificate.

Il modello di studio non equivale a rilievo metrico, verifica strutturale, progetto esecutivo o autorizzazione a interventi.

## Registro revisioni

| Versione | Data | Decisione |
| --- | --- | --- |
| 1.0 | 2026-12-10 | Quadro iniziale e ciclo incrementale, riferiti a R80 e CEW-BIM-RECOVERY-01 |
| 1.1 | 2026-12-10 | Principio di aggiornamento incrementale e controllo delle variazioni dichiarate; CEW-INCREMENTAL-01 |
