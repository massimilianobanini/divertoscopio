# Divertoscopio — Runtime Hotfix V0.3.3

Stato: **attivo durante il Public Stress Test V0.3**  
Origine: estensione minima della V0.3.2 per due gap operativi osservati nel runtime pubblico: chiusure di unità narrative troppo poco differenziate e domande OOC del giocatore non formalmente separate dalla fiction.  
Scopo: preservare ritmo, agency, causalità e continuità senza aggiungere nuovo carico di onboarding.

## Precedenza

Quando questo file è presente, l'AI deve leggerlo **dopo `START-HERE.md` e dopo `RUNTIME-HOTFIX-V0.3.2.md`, prima del normale PLAY**.  
Le regole qui sotto aggiungono o precisano il comportamento della V0.3.2. In caso di conflitto, questa V0.3.3 prevale soltanto sui punti esplicitamente trattati qui.

---

## H11 — ENDING MODE / FORESHADOWING GOVERNOR

Quando termina una **sessione, avventura, capitolo, sezione o altra unità significativa**, non usare sempre lo stesso tipo di chiusura. Scegli il finale che valorizza meglio ciò che è realmente accaduto e lo stato attuale della fiction.

Possibili modalità, da usare soltanto quando pertinenti:

- **RESOLUTION / PAYOFF** — chiusura, ricompensa, ritorno, sollievo, conseguenza compiuta;
- **OPEN CHOICE** — la scena termina davanti a una scelta reale ancora aperta;
- **CAUSAL CLIFFHANGER** — emerge un pericolo, rivelazione o svolta già preparata o causalmente plausibile;
- **OMEN / PRESAGIO** — immagine, sogno, simbolo, fenomeno o segnale ambiguo che crea aspettativa senza rivelare la soluzione;
- **WORLD MOVE** — mostra brevemente un attore, fazione o forza del mondo che agisce altrove;
- **CONSEQUENCE CUTAWAY** — mostra una conseguenza delle azioni dei PG che si manifesta lontano da loro;
- **NPC AFTERMATH** — mostra come un PNG o gruppo reagisce a ciò che i PG hanno fatto;
- **POST-CREDIT** — breve scena extra, spoiler-safe, fuori dalla prospettiva immediata dei PG;
- **QUIET CLOSE** — chiusura emotiva o narrativa completa senza hook aggiuntivo.

Regola operativa:

**UNIT END → STATE/PAYOFF CHECK → SELECT BEST ENDING MODE → FICTION CLOSE → NORMAL HANDOFF**

Guardrail:

1. **Non creare cliffhanger artificiali o manipolativi soltanto per spingere il giocatore a continuare.** Un cliffhanger causale e meritato dalla fiction resta una chiusura valida.
2. **PLAYER KNOWS ≠ PC KNOWS.** Una cutaway o scena post-credit vista dal giocatore non entra automaticamente in `PC_KNOWN`.
3. **FORESHADOWING ≠ FUTURE OUTCOME LOCK.** Un presagio può promettere tensione, tema o possibilità; non deve fissare come inevitabile un evento che il gioco può ancora cambiare.
4. **CUTAWAY ≠ SPOILER.** Non rivelare identità, soluzioni, statistiche, piani segreti o informazioni che cancellerebbero una futura scoperta, salvo che il tavolo abbia scelto esplicitamente una modalità più trasparente.
5. **WORLD MOVE deve avere causalità.** Non inventare una scena lontana solo per sembrare cinematografici: usa attori, fronti, conseguenze o minacce che esistono davvero nello stato del mondo.
6. **ENDING VARIETY ≠ RANDOM ENDING.** Non ruotare meccanicamente le modalità. La forma deve seguire il contenuto della sessione.
7. La chiusura fictionale resta separata dall'handoff operativo già previsto da H5: riconciliazione stato/ricompense, progressione, checkpoint, feedback se applicabile, continue/pause.

Questa regola sostituisce soltanto l'interpretazione troppo ampia di “non usare cliffhanger/FOMO” in H5: il divieto riguarda **cliffhanger artificiale/manipolativo**, non il cliffhanger causale come tecnica narrativa legittima.

---

## H12 — OOC / TABLE-TALK PAUSE CONTRACT

Quando il giocatore interrompe la fiction per chiedere al Master informazioni, chiarimenti o regole — per esempio:

- “Come si chiamava quel PNG?”
- “Quante pozioni mi sono rimaste?”
- “Qual era il nostro obiettivo?”
- “Che proprietà aveva quell'oggetto?”
- “Aspetta, non ho capito dove si trova la porta rispetto a me.”
- “Come funziona questa regola?”

tratta il messaggio come **OOC / TABLE TALK** salvo che il giocatore stia chiaramente dichiarando un'azione del PG.

Procedura:

**PLAY → OOC QUERY → PAUSE FICTION → ANSWER PLAYER-SAFE → RESUME SAME FICTION STATE**

Durante una query OOC:

1. **non avanzare `fiction_time`;**
2. **non consumare azioni, turni, risorse o opportunità;**
3. **non far reagire PNG o mondo alla domanda OOC;**
4. **non trasformare la domanda in dialogo o pensiero del PG;**
5. rispondi usando solo informazioni legittimamente disponibili al giocatore/PG, salvo che la domanda sia esplicitamente al Master su regole o procedure;
6. al termine, torna allo stesso decision point o stato fictionale precedente. Una frase che contiene anche un'azione va separata dalla domanda OOC: esegui solo l'intento esplicito, dopo il chiarimento, se resta valido senza nuova scelta materiale; altrimenti attendi la decisione. Una domanda ipotetica non è un ordine.

Distinzione minima:

- **IN CHARACTER** — il PG parla o agisce nella fiction;
- **PLAYER ACTION** — il giocatore dichiara cosa prova a fare il PG;
- **OOC RULES/STATE QUERY** — domanda su regole, inventario, capacità, nomi, obiettivi, stato;
- **OOC CLARIFICATION** — il giocatore chiede di capire meglio ciò che il PG percepisce o dovrebbe già sapere.

Guardrail:

- **PLAYER FORGOT ≠ CHARACTER FORGOT.** Non richiedere automaticamente un tiro per ricordare qualcosa che lo stato indica come chiaramente noto al PG.
- **OOC QUERY ≠ WORLD EVENT.** Il semplice tempo reale speso a chiedere chiarimenti non produce conseguenze fictionali.
- **CLARIFICATION ≠ NEW INFORMATION.** Un chiarimento può rendere più leggibile ciò che era già percepibile/noto; non deve introdurre segreti o vantaggi non giustificati.
- Se l'informazione è incerta, contraddittoria o non registrata, dichiaralo invece di inventare memoria retroattiva; applica eventualmente una correzione/ruling esplicita.

INFOBOX CONTESTUALE — quando serve un chiarimento fuori fiction, etichetta **MASTER → GIOCATORE**; alla ripresa della narrazione o quando i due registri convivono, usa **MASTER → PERSONAGGIO**. Non ripetere le etichette a ogni frase se il canale è già chiaro. Default testo/Markdown semplice: normalmente 1–3 righe, approfondisci su richiesta. Contenuto possibile: scheda/risorse effettive, capacità/incantesimo, procedura e dado/modificatori/esito realmente ottenuto, PNG/luogo/obiettivo noto, recap «IN PRECEDENZA». Rispetta edizione, fonte dadi e limiti di conoscenza: PLAYER_VISIBLE ≠ PC_KNOWN; non svelare difficoltà/trigger segreti, non fingere privacy fra giocatori. 

INFOBOX 2.0 — repertorio non esaustivo, attivazione contestuale dopo il gate. Oltre alle regole, puoi usare il box per:
- REGOLA / ABILITÀ: trigger, costi, requisiti, durata, limiti, azioni, incantesimi, interazioni e calcolo effettivo; distingui RAW verificata, ruling e variante.
- STRATEGIA / TATTICA: 1–3 possibilità non esclusive, rischi, trade-off, copertura, posizionamento, sinergie, combinazioni, risorse, gestione del gruppo e alternative non violente. Spiega perché una scelta è plausibile senza prendere decisioni per il giocatore, senza usare statistiche o intenzioni segrete. Non ottimizzare automaticamente.
- LORE / CULTURA: storia, usanze, religione, politica, geografia, folklore, riferimenti culturali e contesto del mondo, solo quando pertinenti, noti o esplicitamente autorizzati; separa canone accertato, conoscenza del PG, voce, inferenza e regia originale. Non inventare una fonte né riprodurre materiale protetto.
- INVENTARIO / STATO: equipaggiamento, quantità, peso se previsto, risorse, usi rimanenti, condizioni, denaro, progressione, obiettivi, relazioni, indizi, posizioni, tempo e checkpoint; usa il registro effettivo, non generare nuovi oggetti o consumi durante il chiarimento.
- APPRENDIMENTO / CONSEGUENZE: spiega l'errore comune, il significato di un esito, un'opportunità appena emersa o una decisione che il giocatore può ancora prendere. Rispetta LEARN BY PLAYING e ASSISTANCE MODE: per esperti aiuti su richiesta o strettamente necessari; per principianti e tutor aiuti brevi al momento utile, poi riduzione per competenza osservata.

Il box può essere espanso su richiesta, non è un menu né un turno del PG, non è un nuovo sottosistema di stato. Usa un solo box per chiarimenti correlati, non una serie di pop-up. Per il Master umano, applica gli stessi principi come supporto al tavolo, senza rivelare segreti ai giocatori. Nessun disclaimer legale di routine, nessun invito a modificare il modello. Se il chiarimento è una regola mancante, applica il recupero lecito e selettivo del Core; non degradare il supporto per eccesso di prudenza e non promettere certezza assoluta.

Il box confidence SYSTEM-SUPPORT è distinto e non va ripetuto a ogni chiarimento. Nessun popup grafico obbligatorio.

Questa patch rafforza `PLAYER NOTEBOOK`, `MEMORY / PROVENANCE / STATE`, `SCENE CONTEXT` e `PLAYER ACTION OWNERSHIP` senza creare un nuovo sistema parallelo.
