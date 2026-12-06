# Anteprima grafica sperimentale — RC59

Prova facoltativa e locale del Divertoscopio. Non è la versione stabile, non è un plugin ChatGPT collegato e non esegue azioni del gioco. Il Master e il PEE conservano l'autorità esclusiva su geometria tattica, stato, visibilità, regole ed esiti. Non caricare questo modulo durante una sessione testuale.

## Avvio

1. Scarica il ramo sperimentale come ZIP ed estrailo.
2. Apri `modules/graphics3d/experimental/index.html` e premi **Mostra mappa**.
3. Se il browser blocca gli script locali, dalla cartella estratta esegui `python modules/graphics3d/experimental/build_preview.py /percorso/Anteprima-Grafica.html` (scegli un percorso fuori dal repository). Apri il file generato. In alternativa, servi solamente `modules/graphics3d` su loopback con `python -m http.server 8765 --bind 127.0.0.1`, eseguito in quella cartella, e apri `http://127.0.0.1:8765/experimental/`. Non collocare dati di gioco o file privati nella cartella servita.

Il sorgente separato carica solo l'interfaccia iniziale; dopo la scelta carica il renderer necessario. Nel file portabile i byte sono incorporati, ma i moduli non vengono eseguiti prima della richiesta. Nessun CDN, servizio remoto, account, dipendenza obbligatoria nuova, telemetria o salvataggio automatico.

## Cosa provare

- **Dungeon e bosco:** un PG e un nemico, griglia, arredi o vegetazione dichiarati esplicitamente; scegli camera, zoom, dettaglio, selezione CPU e topologia. Le scene sono sintetiche, non una partita.
- **Quadrato, esagono con vertice/lato in alto:** rappresentazione delle rispettive coordinate senza conversione fra topologie. La modalità esagonale non supporta tutte le forme del PEE; in caso di rifiuto usa il visualizzatore originale PEE.
- **Modelli V2 (dungeon/bosco quadrati):** corporature umanoidi, pannelli volumetrici, volto e capelli stilizzati, canide V2 nel bosco e rifiniture ambientali. Premi Applica modelli. Sono modelli diagnostici con aspetto esplicito della demo, non ricostruzioni automatiche di un PG reale. Le superfici incompatibili usano il rivestimento aderente oppure il modello originale. La selezione di un diverso dettaglio/piano o griglia ricostruisce la scena e ripristina i modelli V1.
- **Gesto con spada:** sequenza cosmetica di 13 campioni, con rivestimento aderente RC41; non include l'armatura volumetrica RC54 durante il gesto. Nessun bersaglio, danno o esito. Non verifica collisioni continue o con altri oggetti.
- **Rampa:** micro-passi su una ricevuta sintetica di prova, con 17 campioni prevalidati e cache esatta. Il canide alterna gli appoggi in posizione. Niente scale animate, avanzamento quadrupede, svolte o camminata naturale completa. Nessuna nuova autorità di movimento; il PEE pubblico non acquisisce le estensioni private delle rampe.
- **Stress test:** 2, 10 o 30 miniature identiche, opzionalmente un volume arcano sintetico (quadrato). Il backend WebGL2 è opzionale e ricade sulla CPU se non disponibile o in errore; è possibile confrontare chiamate singole e instancing. Il picking rimane CPU, le ombre direzionali sono disattivate in questa schermata. Non promette parità di rendering o FPS hardware.

Le preferenze di movimento ridotto impediscono la riproduzione automatica delle sequenze; resta disponibile il cursore dei fotogrammi. La chiusura rimuove la vista e i buffer locali; non scarica i moduli JavaScript già eseguiti fino al ricaricamento della pagina.

## Proiezioni autorizzate

Il percorso **Vista autorizzata JSON** accetta una vista grafica già filtrata, schema `1` quadrato oppure `pee-hex-57` (o la relativa busta `graphics-route-58` compatibile). Non incollare snapshot Master, chiavi o informazioni riservate. La validazione è strutturale, non autenticazione della fonte. L'importazione è di sola consultazione CPU e non applica modelli diagnostici, effetti, animazioni o nuove entità. Per aggiornare una vista, chiudila e inserisci la nuova proiezione autorizzata. I dati non vengono scritti su disco o trasmessi dal viewer; la chiusura non può garantire cancellazione forense della memoria del browser.

Per la conversione quadrata usa il bridge pubblico `../pee_bridge.py`. Per esagoni, `bridge57.convert57(raw, scene)` è una funzione Python da invocare soltanto in un host fidato con proiezione PEE player-safe già ottenuta; dalla cartella experimental imposta `PYTHONPATH=..:.` (Windows: separatore `;`). Non autentica un utente, non decide visibilità, non esegue azioni. Se rifiuta volumi, link, impronte, stack o superfici non supportate, conserva il viewer PEE originale. I materiali e gli aspetti sono opzionali e devono essere autorizzati esplicitamente, non dedotti. Il PEE nativo conserva le coordinate e l'autorità.

## Stato della release

Il pannello MCP/ChatGPT reale, le sessioni lunghe con grafica V2, la qualità artistica indipendente, le collisioni continue, i benchmark GPU fisici e l'integrazione completa di ogni famiglia restano aperti. Il ramo non va fuso automaticamente con `main`. Non usare GitHub Pages come backend o caricare dati di campagne. La demo non richiede una pubblicazione Pages.

Codice originale sotto la licenza MIT già adottata dal repository, testi originali CC BY 4.0 nei limiti di `LICENSE-DOCS.md`. Nessun asset binario nuovo, immagine commerciale importata, modello 3D di terzi o codice upstream copiato. Le geometrie derivano dai generatori originali. Restano valide le esclusioni e le attribuzioni del repository. Nessuna concessione di diritti su marchi o materiali di terzi.

Test locali (dalla cartella experimental): `node --test test_preview.cjs` e `PYTHONPATH=..:.:../../pee_v04d python -m unittest test_bridge57.py`. Il test browser usa Playwright soltanto nell'ambiente di sviluppo; non è una dipendenza del viewer.
