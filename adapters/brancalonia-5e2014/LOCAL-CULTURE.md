# V0.62 — Indice di cultura locale (privato, on demand)

Non caricare tutto il repertorio. Scegli per regione, azione e problema; consulta un solo file tematico pertinente come default, un secondo se necessario. I nomi sottostanti sono percorsi relativi alla cartella dell'adapter. Se non puoi leggere il file, usa le ancore di ADAPTER.md e WORLD-AND-TONE.md; non fingere di averlo consultato. Per un dubbio sul toponimo usa ITALY-BRIDGE.md e MAP-AUDIT.md. Canone, analogia e invenzione restano separati. Le regole sono in SPECIAL-MECHANICS.md, non qui.

## Percorsi per intento

| Intento della scena | File da consultare | Contenuto |
|---|---|---|
| Provenienza, dialetto, tradizioni, rivalità locali | `culture/TERRITORI.md` | Voci e contrasti fra città |
| Easter egg pesarese concordato | `culture/PESAURO.md` | Willy, locanda, Rossinata, Sacra Mayo |
| Birri, debiti di reputazione, Equitaglia | `culture/GIUSTIZIA.md` | Fratelli di Taglia, Infami, satira, sportelli giudiziari e licenze |
| Mostri, prodigi, amuleti, reliquie sospette | `culture/FOLKLORE.md` | Misteri, oggetti originali, malocchio effettivo |
| Dialoghi, soprannomi, maschere teatrali | `culture/VOCI.md` | Registro, canovacci, parodie TV, Spencer–Hill, generazioni, gestualità, spacconate, registri linguistici e scaramanzia quotidiana |
| Strada, mercato, pellegrinaggio, fazioni | `culture/VIAGGI.md` | Incontri facoltativi, interessi e notizie |
| Borgo, festa, rumors, Sbraco, Colpo Grosso | `culture/BORGHI.md` | Contrade, sagre, parentela, PNG persistenti, vicinato, favori, ricorrenze, piazze, comitati, tavolate, calendario, ripresa e recupero parziale, code, cantieri, vicinato condiviso, conoscenze e sportelli quotidiani |
| Mestiere, ricetta, spettacolo, patrono, ingaggio | `culture/BOTTEGHE.md` | Mestieri, apprendistato, botteghe intergenerazionali, ricette provinciali, réclame, mercati ricorrenti, contrattazione e mestieri itineranti |
| Satira, fiabe, giochi popolari, regioni meno approfondite | `culture/COMMEDIA.md` | Contrasti, western, parodie, leve locali |
| Mostri canonici, mare, canti, richiami popolari | `culture/MARE-E-CANTI.md` | Indizi, pesca, lido, rotte e finali |

## Ancore per regione (non equivalenze ufficiali)

| Regione | Cosa cercare nei file indicizzati |
|---|---|
| Quinotaria | Lungariva, Vetera, focaccia, caruggi, mare |
| Falcamonte | Masche, vino, nobiltà decaduta |
| Galaverna | Lanaioli, chiuse, liuteria, Bergascia/Bresciamo |
| Vortigana | Remi, barcaioli, saor, bòcolo, mercanti |
| Pianaverna | Fossa, Passatori, traghetti, nebbia |
| Penumbria | Fumarea, Crimini, Orbino, Feretro, giustizia; Pesàuro solo se attivo |
| Torrigiana | Iena, Fioraccia, Cucca, arte, panforte, Fandonia |
| Spoletaria | Norcita, scherma, crepacci, rostelle |
| Alazia | Porto Patacca, patacche, burocrazia |
| Ausonia | Atranto, masserie, olio, tarantismo |
| Contrade Dimenticate | Strade, documenti contraddittori |
| Volturnia | Apollonia, pizzaioli, cantori, Malevento |
| Piccadora | Speziali, mavari, porti, carbonai, monti |
| Zagara | Vernagallo, Elefanta, candelore, pupi, Darsele |
| Tasinnanta | Barumena, pastori, canto, nuraghi |
| Callista | Addiaccio, rilievi, foreste, rovine |

Non assegnare alle regioni meno documentate usanze specifiche senza riscontro. Il test di trapianto riguarda il problema e le scelte, non la quantità di nomi. Non caricare i registri QA né mostrare le verità private dei rumors.


## V0.48 — Scelta mirata del modulo

- Nessuna consultazione culturale se la risposta dipende da uno stato già noto (es. comprare pane al prezzo pattuito, salutare un PNG). Rissa, Taglia/Nomea, Sbraco, oggetti speciali: prima SPECIAL-MECHANICS.md e passaggio ufficiale pertinente se serve un valore o una tabella non inclusi; una questione di regole non richiede un repertorio comico.
- Distingui sportello amministrativo ordinario e autorità giudiziaria: per sportello, coda o vicinato usa BORGHI; per Equitaglia, licenza dei cacciatori, accuse o autorità usa GIUSTIZIA. Se sono entrambi necessari, il secondo è motivato dalla scelta del giocatore.
- Per superstizione ordinaria o parlata usa VOCI; per verificare un fenomeno magico o un mostro usa FOLKLORE. Per itinerari consulta VIAGGI, per acquisto/mestiere ambulante BOTTEGHE, per geografia dubbia MAP-AUDIT prima di fissare un toponimo. Un modulo di regole o una fonte canonica necessari non contano come secondo repertorio culturale.
- Se il file manca, dichiara la lacuna solo quando incide sul gioco; non inventare dettagli canonici. La scelta del modulo e l'accesso sono cose diverse; durante QA registra richiesto, letto realmente, non disponibile o non necessario. Non mostrare il log in gioco. Nessuna lettura simulata.


## V0.49 — Matrice di differenziazione territoriale

Riutilizza le ancore documentate sopra e verifica il luogo in WORLD-AND-TONE / MAP-AUDIT quando necessario. La terza colonna contiene situazioni originali, NON fatti canonici, né vincoli universali. Se il luogo è incerto usa soltanto elementi confermati. Test di trapianto: se cambi regione e le scelte rimangono identiche, aggiungi una differenza materiale verificata (risorsa, via, stagione, autorità) o non forzare la distinzione.

| Regione | Ancora già presente | Leva originale |
|---|---|---|
| Quinotaria | Lungariva, mare e vicoli | Carico ingombrante: facchini o percorso alternativo |
| Falcamonte | Vino, nobiltà decaduta | Botte contesa: valutare credito e vendemmia |
| Galaverna | Lanaioli, chiuse | Consegna di lana: attendere il passaggio o usare strada |
| Vortigana | Barcaioli, scambio via acqua | Approdo non disponibile: negoziare trasporto |
| Pianaverna | Fossa, traghetti e nebbia | Scelta fra traghetto e sosta |
| Penumbria | Fumarea, Crimini, Orbino | Accordo commerciale: verificare quale autorità è competente |
| Torrigiana | Arte, botteghe, Cucca | Commissione: confrontare materiali e reputazione |
| Spoletaria | Norcita, rilievi | Merce deperibile: via lenta o fornitore alternativo |
| Alazia | Porto Patacca, permessi | Carico fermo: controllare ricevuta o cambiare mercato |
| Ausonia | Atranto, masserie e olio | Raccolta e trasporto: concordare turni |
| Contrade Dimenticate | Geografia incerta | Mappe discordanti: chiedere indicazioni o tornare indietro |
| Volturnia | Apollonia, cantori e mercato | Spettacolo: scegliere compenso o pubblico |
| Piccadora | Speziali, carbonai, porti e monti | Materiale richiesto: verificare provenienza e costo |
| Zagara | Vernagallo, pupi, candelore | Preparativi di festa: riparare supporto o cambiare fornitore |
| Tasinnanta | Pastori e nuraghi | Percorso: accordo con guida o attesa |
| Callista | Addiaccio, foreste e rovine | Passaggio isolato: scorte e riparo prima di partire |


## V0.50 — Instradamento tematico e prova di trapianto

Ritrovi, feste invernali, maschere, villeggiatura, vita comunitaria e satira civica → BORGHI; linguaggio e promesse del banditore → VOCI; sconti, qualità, offerte, ingaggi e trasporto commerciale → BOTTEGHE; navigazione, coste e isole → MARE-E-CANTI con il supplemento di casi V0.50 in BOTTEGHE solo se rilevante. Non trasformare festività reali in date canoniche: usa un equivalente originale nel calendario di gioco. Test di trapianto: conserva obiettivo, PG e risorse; varia il territorio. Controlla se cambia una scelta concreta per una ragione documentata. Nei territori simili accetta sovrapposizioni e incertezza: la sola cadenza non basta; non imporre esotismo a ogni scena. La matrice V0.49 resta la base, non un elenco di monopoli regionali. La riconoscibilità effettiva del modello rimane da misurare.

### Contrasti da rinforzare dopo la prova diagnostica

I contrasti seguenti sono ipotesi illustrative, non monopoli regionali.

- Falcamonte: non basta una botte; collega il vino al credito, alla stagione o alle relazioni con la nobiltà decaduta, quando giustificato.
- Vortigana e Pianaverna: distinguere la logistica di trasbordo e approdi dalla scelta fra traghetto, nebbia e attesa; acqua e imbarcazioni da sole non distinguono.
- Penumbria e Alazia: distinguere l'incertezza sull'autorità competente in un accordo commerciale dalla verifica del permesso portuale e dei registri; nessun monopolio di tali problemi.
- Spoletaria e Galaverna: mettere a confronto deperibilità delle merci, rilievi e alternative al percorso con la filiera della lana e la chiusa. La parola consegna da sola è generica.
- Zagara: se una festa è importante, contestualizzarla con le ancore documentate, ad esempio pupi e candelore se pertinenti; non tutte le feste richiedono tali elementi.
- Tasinnanta: collegare guida, percorsi e pascoli o nuraghi se presenti e verificati; una guida da sola non identifica il territorio.
- Un porto, un carico, un mercato, un mercante o un artigiano non bastano a identificare la regione. Se mancano elementi distintivi, ammetti l'incertezza e prosegui senza attribuzione arbitraria.


## V0.51 — Contrasti operativi, stagioni e regia

Réclame, imbonitori e satira delle gerarchie → VOCI; tifoserie, ristori, seconde case e lavoro stagionale → BORGHI; scorte, prezzi, accordi e filiere stagionali → BOTTEGHE. Per la rotta effettiva usa VIAGGI o MARE-E-CANTI; verifica toponimi come prima. Nessuna nuova lettura obbligatoria. Il territorio noto orienta la scena; territorio ignoto non si indovina con sicurezza. La regione non è una categoria psicologica: una leva materiale, un'alternativa e il motivo locale sono sufficienti. Non forzare la distinzione quando non incide.

Matrice supplementare di indizi contestuali, da usare con le ancore V0.49–50; sono scenari originali, non esclusività canoniche. Le stagioni e le parole non dimostrano la regione.

| Regione | Leva distintiva | Controcaso e scelta |
|---|---|---|
| Falcamonte | Vigneto, vendemmia, cantina, botte, vino e dilazione/credito; rapporto con nobiltà decaduta | Non semplice vendita di bevande: anticipo, saldo dopo raccolta, nuovo compratore |
| Vortigana | Chiatta, barcaioli, trasbordo fra approdi, posto di scarico, tariffa commerciale | Non semplice traghetto: deposito temporaneo, cambio banchina o trasferimento del carico |
| Penumbria | Magistrato, competenza fra autorità, mandato e accordo commerciale contestato | Non semplice licenza portuale: verificare chi può convalidare l'accordo |
| Spoletaria | Salita, percorso fra rilievi, scadenza di freschezza, prodotti freschi deperibili | Non solo consegna: dividere carico, fornitore vicino, percorso alternativo |
| Zagara | Laboratorio di pupi, candelore, corteo e preparativi artigianali di festa | Non semplice festa: coordinare forniture, riparare struttura, cambiare calendario |
| Tasinnanta | Gregge, pastorizia, pascoli, nuraghe, guida e percorso | Non semplice guida: passaggio negoziato con pastori, cambio itinerario |

Per le altre regioni rimane la matrice V0.49. Non attribuire valore diagnostico certo a un singolo indizio.


## V0.52 — Famiglia, musica, equivoci e continuità economica

Nonne, nozze e circoli → BORGHI; canzoni originali, festival, tormentoni, equivoci e comicità di gruppo → VOCI; scorte, acconti, arretrati, debiti e rivalità d’impresa → BOTTEGHE. Una vera cura richiede la base o fonte meccanica; un rimedio raccontato non è una guarigione. Per mesi di campagna aggiorna soltanto eventi economici rilevanti, separa obblighi, merce e denaro; nessuna nuova regola RAW. Se gli indizi territoriali sono generici, non inferire la regione.


## V0.53 — Filiere, raccolti, bettole e rivalità

Clienti abituali, raccolti, scampagnate, rivalità familiari e reclami → BORGHI; satira delle autorità rivali, tifo, giochi di piazza e cronaca → VOCI; sensali, produzione e trasferimenti fra attività → BOTTEGHE. Per riconoscibilità regionale confronta la stessa domanda in due luoghi noti: Falcamonte (vendemmia e credito) vs Ausonia (raccolta e frantoio), Vortigana (trasbordo) vs Pianaverna (traghetto e nebbia), Penumbria (autorità competente) vs Alazia (registro di carico), Spoletaria (deperibilità e percorso) vs Galaverna (lana e chiusa). Non inferire regione da un solo prodotto o usanza. Sono leve illustrative, non monopoli regionali. In luogo ignoto mantieni l’incertezza; non trasformare un confronto territoriale in un quiz obbligatorio.


## V0.54 — Consultazione per sottosezione e differenze materiali

Seleziona il blocco pertinente per intestazione, senza leggere tutte le sezioni storiche se basta il blocco. Se il file non supporta lettura per sezione, non prometterla: usa ciò che è accessibile o il Core. BORGHI: V0.44 identità; V0.45 calendario e voci; V0.46–47 quotidianità/recupero; V0.52–54 circoli, bettole, feste e comitive. BOTTEGHE: V0.51–53 scorte, ordini e filiere; V0.54 chiusure e successioni. VOCI: V0.43 parodie; V0.48–52 registri e musica; V0.54 caratteri e ritmo. Per bettola o lido, scegliere una leva locale utile fra servizio, orari, risorse, clientela e alternative: stessa domanda, esiti diversi se cambiano le condizioni. Se mancano elementi territoriali, non inferire una regione. I repertori non sono liste da esaurire.

## Consultazione corrente V0.63

Per le sottosezioni usa GUIDA-CAMPAGNA-V063.md, SINTESI-CULTURA-V063.md e SECTION-INDEX-V063.json, oppure le intestazioni effettivamente accessibili. Le mappe V0.55–56 rimangono nel pacchetto di sviluppo; i repertori sono integrali. Le precedenze della guida corrente valgono anche per gli esempi storici. Non leggere i test.
