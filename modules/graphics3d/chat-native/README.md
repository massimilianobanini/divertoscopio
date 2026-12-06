# Divertoscopio — motore grafico RC60-J (candidato sperimentale)

Base pubblica: ramo `graphics-preview-rc59`, commit `3002607c0b7b26b051b06340bea5dbdc61d77858`. Non sostituisce il Core, il PEE, il visualizzatore RC59 o la modalità testuale. Codice originale coerente con le licenze MIT e CC BY 4.0 già adottate nel repository; si applicano le esclusioni e le attribuzioni esistenti. Nessun servizio esterno, plugin MCP, abbonamento supplementare o asset di terzi introdotto.

## Uso previsto

1. Non aprire né leggere questo modulo durante una sessione esclusivamente testuale. Attivarlo soltanto dopo una richiesta esplicita di grafica.
2. Il Master esegue il PEE originale in un ambiente fidato e usa `pee_bridge.export_authorized(..., master=True)` dopo aver autorizzato l'osservatore. Non trasmettere snapshot Master, ID interni, stanze segrete o attori ignoti al renderer.
3. `python build.py --view vista_autorizzata.json --visual-meta metadati_autorizzati.json --out pannello.html` genera un sorgente autonomo per l'integrazione in una superficie interattiva compatibile. Node e Python sono strumenti di preparazione, non requisiti che il giocatore deve installare per il pannello già preparato. Senza `--view`, si genera esclusivamente la fixture di test. Non confondere il sorgente HTML archiviato con l'esperienza desiderata in chat: nessun download è richiesto durante il gioco integrato. La disponibilità del repository non installa né attiva automaticamente una UI nel client ChatGPT.
4. Il pannello locale può ricevere una nuova proiezione autorizzata oppure un delta valido del bridge originale. Gli asset selettivi si producono con `node scene_assets.cjs < vista_autorizzata.json`; l'integrazione passa il bundle con la revisione corrispondente. Non inviare in anticipo gli asset o le viste di ambienti futuri. La validazione strutturale non autentica la fonte; il Master/host è fidato. `setIntent` è il callback di proposta, non di risoluzione. La superficie host deve chiedere conferma esplicita prima di inviare la proposta al Master; il Master controlla sempre la revisione corrente, autorizza e risolve l'azione secondo le regole e il PEE. Se il client non supporta l'interazione o gli aggiornamenti, dichiararlo; non simulare un'esecuzione né un esito.

## Proporzioni e meccanismi

`heights_m` è una mappa da ID pubblico di un attore noto ad altezza illustrativa in metri (0,03–30). Il Master può specificare, per esempio, 1,75 m per un umano e 1,05 m per un goblin. Sono valori di esempio, non valori RAW obbligatori. Se mancano altezze esplicite, il renderer usa i preset illustrativi per le specie riconosciute; non deduce specie da un nome narrativo. L'altezza viene rapportata alla scala della griglia e, quando disponibile, alla mesh neutra senza armi sollevate o copricapo. L'impronta tattica resta quella PEE, separata dall'altezza artistica. Le altezze delle creature non supportate devono essere autorizzate esplicitamente; il simbolo è il fallback quando non è disponibile un modello fedele.

`doors` associa un ID pubblico di porta di legno osservata a `hinge` (-1 sinistra, +1 destra), `swing` (+1 interno, -1 esterno), `open_angle` (0–90 escluso 0) e opzionalmente `ajar_angle` (fra 0 e open_angle). Una porta incernierata deve coincidere con il bordo PEE osservato. Sono supportati i quattro orientamenti cardinali. Le informazioni sul meccanismo e lo stato devono essere autorizzate separatamente; non si inventano cardini di passaggi segreti o scorrevoli. In assenza di meccanismo noto non viene inventata una rotazione dell'anta aperta. Il laboratorio meccanico è confinato alla fixture sintetica.

`combatants` contiene, se fornito, gli ID pubblici degli attori osservati pertinenti alla vista tattica. La vista tattica seziona le pareti, mantiene le tracce delle barriere, inquadra gli attori pertinenti e usa un segno di selezione per gli attori noti occultati visivamente. Non cambia la visibilità del PEE. Il cambio piano è solo una scelta di rappresentazione; i movimenti verticali richiedono il Master/PEE. La composizione progressiva è cosmetica, interrompibile, rispetta la preferenza di movimento ridotto e non anticipa informazioni.

## Collaudo riproducibile

In un ambiente di sviluppo con Python, Node, Chromium e Playwright disponibili:

```sh
python build.py
python test_browser.py
python test_stress.py
python test_doors.py
python test_live.py
python test_final.py
```

I test generano evidenze locali. I test reali PEE richiedono i moduli pubblici originali nella struttura del repository. Nel pacchetto privato sono conservati i riferimenti verificati per ripetere il collaudo; il delta pubblico non duplica quei moduli. `node export.cjs` e `node opt.cjs` rigenerano i 12 asset della fixture. La versione ad alta risoluzione da 4.508 triangoli è decodificata soltanto su richiesta nella fixture; le proiezioni di gioco usano i modelli RC59 compilati selettivamente in base alle varianti autorizzate.

## Limiti aperti e gate di pubblicazione

Il percorso locale usa realmente i sorgenti PEE e i renderer JS in Chromium, ma il callback/host che trasporta le azioni e gli aggiornamenti è simulato. Non è stato collaudato il client ChatGPT reale né garantita la persistenza dello stesso pannello fra messaggi. Non è stato ancora provato un actual play completo della RC60-J. Non sono state recuperate integralmente le demo A/B. Sono fuori dal perimetro collaudato: tutte le combinazioni degli asset, V2 dettagliata personalizzata per ogni attore di una partita, materiali/ombre avanzati e tutte le animazioni RC59, griglie esagonali nel pannello nativo, porte segrete non incernierate, collisioni continue illustrative, prestazioni su dispositivi fisici e campagne lunghe. Per geometrie non supportate non inventare una conversione: conserva il percorso PEE/RC59 appropriato o descrivi il limite. Non promuovere a versione stabile; il ramo sperimentale richiede autorizzazione esplicita e gate di actual play.
