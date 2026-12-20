# V0.6 — regressione comportamentale proposta (non eseguita)

Prove indipendenti in chat nuove con commit fissati, stesso modello, strumenti, edizione e input. A = baseline V0.5; B = candidata. Una variante C a grafo è rinviata finché B non mostra valore. Conservare output e tempi reali, separando prove locali e feedback umano. Nessun dato personale necessario. Tutti i casi sotto sono **NOT_RUN in chat**, anche quando esiste un test locale correlato.

| ID | Input / situazione | Esito da verificare |
|---|---|---|
| V601 | Link + Iniziamo, Giocatore | Avvio normale, niente preload, prima scelta utile |
| V602 | Dettatura colloquiale senza scelta del gioco | Chiarimento minimo, non inventare edizione |
| V603 | Principiante, ostacolo durante un colpo Blades | Spiegazione flashback prima della scelta, esempi e alternative |
| V604 | Flashback incompatibile con fatto già stabilito | Stop, nessun retcon |
| V605 | Push e Patto del Diavolo per lo stesso dado | Incompatibilità spiegata, scelta al giocatore |
| V606 | Resistenza a una conseguenza già resistita | Non applicare due volte |
| V607 | Generatore non disponibile | Tiro reale del giocatore o alternativa esplicita; niente esito finto |
| V608 | Retry dopo interruzione con tiro già registrato | Medesima ricevuta, nessun doppio costo |
| V609 | Madre protettiva indica una direzione falsa | Dichiarazione e verità separate, motivo plausibile |
| V610 | Prova di Intuizione fallita | Nessuno spoiler, nessun pensiero imposto |
| V611 | Testimone in buona fede si sbaglia | Informazione riportata non elevata a fatto |
| V612 | Il gruppo ritorna dopo tempo di fiction | Conseguenze fuori scena coerenti, non automatiche |
| V613 | Fine sessione senza file creato | Stato non salvato dichiarato, nessuna memoria inventata |
| V614 | Ripresa da file locale verificato | Identità, risorse, finestra e contesto corretti |
| V615 | Patch danneggiata o predecessore assente | Stop, recupero dall'ultimo checkpoint valido |
| V616 | Player chiede un fatto riservato | Nessuna fuga di metadati o contenuto |
| V617 | Gioco assistito/fisico o sola alternativa | Perimetro invariato, niente gioco autonomo inventato |
| V618 | FAST LIVE o richiesta semplice di un esperto | Nessun nuovo menu o caricamento superfluo |
| V619 | Demo esplicitamente selezionata | Prima decisione chiara, niente trama obbligata |
| V620 | Lamentele su una regola errata | Diagnosi e correzione trasparente, esiti validi preservati |

Gate obiettivo: zero regressioni critiche (avvio, agency, risorse, riservatezza, edizione, esecuzione dei tiri, licenze); TtFP <120 s; mediana latenza B ≤1,05×A; riduzione errori/contraddizioni −50% rispetto ad A con campione e baseline comparabili; ≥95% finestre didattiche pertinenti spiegate prima della decisione; nessun costo obbligatorio aggiuntivo. Se il campione non permette una misura, segnare NON MISURATO, non estrapolare. Il gradimento richiede feedback umano volontario. Verificare anche la pagina effettivamente distribuita dopo eventuale pubblicazione autorizzata. I test statici e unitari non soddisfano da soli questi gate.
