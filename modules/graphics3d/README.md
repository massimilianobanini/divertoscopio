# Motore grafico sperimentale — RC27

Modulo locale facoltativo del Divertoscopio. Non è un pannello persistente di ChatGPT e non è necessario per giocare. Il Master e il PEE conservano l'autorità esclusiva su geometria, azioni, esiti, visibilità e regole.

## Uso

Scarica il repository e apri `modules/graphics3d/index.html` in un browser. Se il browser limita i file locali, avvia `python -m http.server 8765 --bind 127.0.0.1` dalla sola cartella del modulo e apri `http://127.0.0.1:8765/`. Non collocare dati di gioco o file privati nella cartella servita. Per ottenere una demo portatile con laboratori sintetici, esegui `python tests/build_demo.py /percorso/Demo-Roccanera.html` dalla cartella del modulo e apri il risultato. Non richiede connessioni esterne.

Scegli testo, schema, griglia, pianta illustrata, pergamena, pixel art, 3D o diorama. I renderer 3D e le mesh si caricano soltanto dopo la scelta 3D nella versione a file separati; nella demo portatile il codice è incorporato, ma non viene eseguito sino alla scelta. WebGL se disponibile, fallback software o SVG. Ruota, inclina, ingrandisci, seleziona oggetti e piani conosciuti. Le proposte non risolvono azioni: copiale al Master. Importa una vista JSON o un delta player-safe verificato dal Master, mai uno snapshot Master. Il salvataggio browser è esplicito, non un backup canonico né un confine di autenticazione; usa un profilo browser fidato ed evita dispositivi condivisi.

## Perimetro e limiti

- Geometrie procedurali originali, miniature senza basetta, 35 ambienti e 268 ricette condivise (consultazione opzionale di `assets/encounters/catalog.js`), stili e livelli di dettaglio. Le ricette sono suggerimenti grafici, non incontri automatici, inventario o statistiche. Armatura e accessori solo quando espliciti; abbigliamento neutro illustrativo altrimenti.
- Celle e piani osservati, quote discrete, celle senza superficie, luce e volumi osservati; rilievo triangolato su quattro offset in mm esplicitamente autorizzati, centro PEE invariato, 2D/voxel schematici. Non dedurre collisioni o percorribilità dal rilievo. La rampa del laboratorio è una dimostrazione sintetica, non una funzionalità tattica del PEE pubblico. Non inviare cue di rampa in una partita pubblica.
- Gesti e particelle CPU puramente illustrativi, soltanto su dati autorizzati; rispettano preferenze di movimento ridotto. Nessuna garanzia di FPS, rigging universale o qualità fotorealistica.
- `legacy_bridge.py`: converte una vista legacy autorizzata, schematica. `pee_bridge.py`: converte una proiezione tattica PEE V0.4D già filtrata e costruisce delta; non esegue azioni. La funzione `export_authorized` va invocata esclusivamente da un host Master fidato: `master=True` non autentica un utente. Non inviare dati privati al browser. Nessun server di sessione, MCP, OAuth, polling o host ChatGPT nel perimetro pubblico.
- Non caricare né consultare renderer, catalogo, asset o questo modulo durante la partita testuale; il fallback PEE preesistente resta invariato. Usare il viewer solo su richiesta grafica e soltanto se concretamente disponibile. Nessun adapter GDR viene alterato.

## Test e licenze

`node --test tests/*.test.cjs` e `python -m unittest discover -s tests -p test_budget.py`. Test del bridge: `PYTHONPATH=tests:. python -m unittest test_bridge test_kit`; per i test PEE reali impostare `PEE_ADVANCED_PATH` alla directory del package pubblico `pee` e `PEE_LEGACY_PATH` al PEE legacy. Verifica fisica di GPU e mobile ancora necessaria.

Codice originale: licenza MIT del repository; testi originali: CC BY 4.0 nei limiti del file LICENSE-DOCS.md. Le anteprime sono generate proceduralmente dal codice originale, non asset commerciali importati; nessuna concessione CC0 separata è dichiarata. L'approvazione del titolare per la distribuzione delle anteprime è parte del gate privato.
