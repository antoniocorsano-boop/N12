# CEW-DEPOT-01 — Deposito originale permanente

## Obiettivo
Una sola acquisizione dal commit archivistico immutabile di **TAV-02S**, insieme ai **nove file originali del visualizzatore CEW** già recuperati nel ramo della PR #187. Il pacchetto completo viene archiviato in Libreria e resta riutilizzabile offline. Non si autorizzano geometria, identità inter-tavola, quote Z o scritture canoniche.

## Identità della sorgente
- Commit fonte: `78c20a52db4f391ce0d13b9705b9f04737e218c9`
- Percorso: `archive/documentazione_originaria/tavola2-2.pdf`
- Blob Git: `f29554feb301886888e018c51b163f3ee72f4bac`
- SHA-256: `cd03839589e60ee46b3fd398d6a9fabca1a446859e6693a47d0f83d0e930520f`
- 660.309 byte.

## Contratto operativo
Il flusso GitHub Actions è intenzionalmente **a esecuzione singola**, attivato soltanto dall'introduzione/modifica della propria definizione nel ramo candidato. Recupera i byte da GitHub con una seconda operazione checkout fissata al commit originale, NON scaricandoli mediante il DNS del laboratorio. I moduli della vista storica mantengono le nove impronte Git blob; il ricostruttore blocca un file assente, alterato, symlink o un PDF il cui SHA sia differente.

Prodotti del singolo flusso: ZIP `CEW_DEPOT_01.zip` con i 17 file (PDF, nove componenti storici, sette componenti CEW di riuso) più manifesto, e ricevuta JSON con SHA-256 dello ZIP.

Il temporaneo artifact GitHub dura 30 giorni: **l'archiviazione in Libreria del pacchetto ZIP è obbligatoria** prima della scadenza. L'originale resta comunque nel commit archivistico GitHub.

## Qualificazione
- Test locali del costruttore: otto casi compresi difetti intenzionali.
- Qualificazione reale del pacchetto: verificare workflow, scaricare artefatto, verificare ZIP e SHA256 e salvare copia in Libreria.
- La completa esecuzione HTTP/browser del visualizzatore con fonte PDF e registri rimane un gate autonomo; NON è qualificata dalla sola acquisizione.