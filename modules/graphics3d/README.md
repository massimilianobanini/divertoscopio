# Motore grafico sperimentale — RC27

Modulo locale facoltativo del Divertoscopio. Non è un pannello persistente di ChatGPT e non è necessario per giocare. Il Master e il PEE conservano l'autorità esclusiva su geometria, azioni, esiti, visibilità e regole.

## Uso

Scarica il repository e apri `modules/graphics3d/index.html` in un browser. Se il browser limita i file locali, avvia `python -m http.server 8765 --bind 127.0.0.1` dalla sola cartella del modulo e apri `http://127.0.0.1:8765/`. Non collocare dati di gioco o file privati nella cartella servita. Per ottenere una demo portatile con laboratori sintetici, esegui `python tests/build_demo.py /percorso/Demo-Roccanera.html` dalla cartella del modulo e apri il risultato. Non richiede connessioni esterne.

Scegli testo, schema, griglia, pianta illustrata, pergamena, pixel art, 3D o diorama. I renderer 3D e le mesh si caricano soltanto dopo la scelta 3D nella versione a file separati; nella demo portatile il codice è incorporato, ma non viene eseguito sino alla scelta. WebGL se disponibile, fallback software o SVG. Ruota, inclina, ingrandisci, seleziona oggetti e piani conosciuti. Le proposte non risolvono azioni: copiale al Master. Importa una vista JSON o un delta player-safe verificato dal Master, mai uno snapshot Master. Il salvataggio browser è esplicito, non un backup canonico né un confine di autenticazione; usa un profilo browser fidato ed evita dispositivi condivisi.

### Salvataggi di campagne lunghe

Il viewer conserva le ricevute esatte per riconoscere i replay. Limiti condivisi da aggiornamento e ripristino: 50.000 ricevute e 8.000.000 unità UTF-16 complessive delle firme canoniche (vale il primo limite raggiunto). File JSON fino a 48 MB decimali; l'esportazione usa JSON compatto. I salvataggi precedenti che rispettano questi limiti e il contratto delle ricevute restano importabili. Il salvataggio nel browser può fallire per la quota di spazio locale: in tal caso esporta il file. Non è un backup canonico del Master.

Al limite, un nuovo evento viene rifiutato **prima** di modificare la vista; replay identici restano innocui e quelli conflittuali restano rifiutati. Esporta il salvataggio e richiedi al Master una nuova proiezione autorizzata, con nuova catena di aggiornamenti. Non cancellare ricevute dal file per aggirare il limite. Non inviare vecchi delta alla nuova catena. I salvataggi sono dati locali non autenticati, non una prova dell'autorità del Master.

## Perimetro e limiti

- Geometrie procedurali originali, miniature senza basetta, 35 ambienti e 268 ricette condivise (consultazione opzionale di `assets/encounters/catalog.js`), stili e livelli di dettaglio. Le ricette sono suggerimenti grafici, non incontri automatici, inventario o statistiche. Armatura e accessori solo quando espliciti; abbigliamento neutro illustrativo altrimenti.
- Celle e piani osservati, quote discrete, celle senza superficie, luce e volumi osservati; rilievo triangolato su quattro offset in mm esplicitamente autorizzati, centro PEE invariato, 2D/voxel schematici. Non dedurre collisioni o percorribilità dal rilievo. La rampa del laboratorio è una dimostrazione sintetica, non una funzionalità tattica del PEE pubblico. Non inviare cue di rampa in una partita pubblica.
- Il carico 3D è limitato a 2.000.000 vertici per piano renderizzato (conteggio delle istanze e delle mesh alternative, limite prudenziale). Se viene superato, la griglia resta utilizzabile con la vista autorizzata intatta. Quote che, convertite in unità di cella, superano 1.000.000 in valore assoluto o non sono finite usano lo stesso fallback; non si modifica la scala canonica. Non è una promessa di prestazioni su tutti i dispositivi.
- Gesti e particelle CPU puramente illustrativi, soltanto su dati autorizzati; rispettano preferenze di movimento ridotto. Nessuna garanzia di FPS, rigging universale o qualità fotorealistica.
- `legacy_bridge.py`: converte una vista legacy autorizzata, schematica. `pee_bridge.py`: converte una proiezione tattica PEE V0.4D già filtrata e costruisce delta; non esegue azioni. La funzione `export_authorized` va invocata esclusivamente da un host Master fidato: `master=True` non autentica un utente. Non inviare dati privati al browser. Nessun server di sessione, MCP, OAuth, polling o host ChatGPT nel perimetro pubblico.
- Non caricare né consultare renderer, catalogo, asset o questo modulo durante la partita testuale; il fallback PEE preesistente resta invariato. Usare il viewer solo su richiesta grafica e soltanto se concretamente disponibile. Nessun adapter GDR viene alterato.

## Test e licenze

`node --test tests/*.test.cjs` e `python -m unittest discover -s tests -p test_budget.py`. Test del bridge: `PYTHONPATH=tests:. python -m unittest test_bridge test_kit`; per i test PEE reali impostare `PEE_ADVANCED_PATH` alla directory del package pubblico `pee` e `PEE_LEGACY_PATH` al PEE legacy. Verifica fisica di GPU e mobile ancora necessaria.

Codice originale: licenza MIT del repository; testi originali: CC BY 4.0 nei limiti del file LICENSE-DOCS.md. Le anteprime sono generate proceduralmente dal codice originale, non asset commerciali importati; nessuna concessione CC0 separata è dichiarata. L'approvazione del titolare per la distribuzione delle anteprime è parte del gate privato.

## Anteprima grafica sperimentale (ramo di prova)

Nel ramo sperimentale è disponibile il [viewer di prova separato](experimental/README.md) per mappe quadrate/esagonali, scene sintetiche e modelli V2. Non fa parte del percorso narrativo o della visualizzazione stabile. Le anteprime binarie preesistenti restano riferimenti storici V1 e non rappresentano necessariamente il rendering del ramo sperimentale. Non è un collegamento MCP a ChatGPT.
