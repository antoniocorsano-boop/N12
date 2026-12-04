# CEW-XYZ-00 · Prima vista professionale B0 — specifica operativa
Stato: **DESIGN ONLY**, nessuna schermata pubblicata.

## Schermata unica
Una tavola originale a tutto schermo e ingrandibile. Sovrapposizioni grafiche disattivabili: assi dei pilastri, linee di quota, tacche, incroci e collegamenti fra documenti. Tocco sul pilastro → evidenzia l'asse e mostra un pannello inferiore molto compatto.

### Pannello contestuale del pilastro
1. Identità visuale: *pilastro 32* (esempio su TAV-02S) e fonte originale.
2. Relazioni osservate: *31–32 = 6,25 m; 32–33 = 4,95 m*, senza affermare che quelle quote fissino la coordinata globale.
3. Collegamenti tra tavole: *non ancora qualificati*. Azione «Cerca nelle altre tavole» avvia verifiche, non unisce automaticamente elementi.
4. Livello Z: **non determinato** finché non viene associata una quota primaria e il riferimento verticale.
5. Azioni separate: **Confermo la lettura**, **Rettifico**, **Segnalo conflitto**, **Esamina l'origine**.
6. Nessun comando «Approvo il modello strutturale» associato alla semplice lettura.
7. Le correzioni generano una nuova ricevuta e non alterano mai il documento originale.

## Ciclo minimo da verificare su smartphone
Apri TAV-02S → tocca pilastro 32 → osserva due incroci e fonti → scegli altra tavola → ottieni risultato confermato/ambiguo/ND → eventualmente rettifica → ritorna al disegno. Persistenza e modello 3D verranno implementati dopo il contratto dei dati.

## Criteri UX e processo
- Non mostrare tabella come interfaccia primaria.
- Nessun controllo fittizio o pulsante senza azione.
- Mantieni visibile il numero del pilastro durante lo scorrimento/ingrandimento.
- Le informazioni più dettagliate sono apribili su richiesta.
- Stato `ND` sempre visibile, mai rappresentato come uno zero geometrico.
- Prima schermata da costruire riusando il visualizzatore CEW esistente, non creando un nuovo visualizzatore.
