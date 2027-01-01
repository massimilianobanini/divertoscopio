# Limiti attuali del Divertoscopio — Public Stress Test

Il Divertoscopio è **gratuito, con Core open source, moduli a licenza specifica e ancora in fase di test pubblico**. Questa pagina spiega cosa aspettarti; **non è necessario leggerla tutta prima di iniziare**.

## Stato attuale — Public Stress Test V0.6, 20 dicembre 2026

La V0.6 è pubblica in forma sperimentale. Le nuove funzionalità hanno superato i controlli tecnici del repository, ma restano da verificare in partite indipendenti. Consulta i [limiti aggiuntivi della V0.6](#v06--limiti-aggiuntivi) e il registro [SYSTEM-SUPPORT](SYSTEM-SUPPORT.md). Nessuna nuova garanzia di latenza, memoria automatica o correttezza RAW.

## Stato storico della release — V0.5, aggiornamento testuale del 7 dicembre 2026

- Il consolidamento precedente ha avuto controlli Python e browser offline; per questo aggiornamento i controlli locali non equivalgono a una nuova esecuzione CI o a partite indipendenti.
- Il gioco è testuale: nessuna mappa interattiva o sincronizzazione grafica. Su richiesta esplicita sono possibili immagini statiche, se supportate dalla piattaforma; non sono una verifica geometrica o meccanica.
- Il modulo sperimentale di integrità della partita controlla risorse intere limitate, turni, ricevute, fatti espliciti e ripristino del proprio registro quando eseguito. Non verifica da solo il canone narrativo, le regole del GDR, la correttezza degli esiti dell'adapter o le autorizzazioni di rete. Nessuna integrazione automatica completa con la chat. Se non può essere eseguito, resta il controllo testuale.
- I menu iniziali restano invariati. Aiuto contestuale e varietà narrativa sono contratti da verificare con utenti reali; l'obiettivo di due minuti non è garantito per tutte le piattaforme e situazioni.
- Ultra-Garanzia 1.1: condizioni pubbliche attive; richieste valutate manualmente. Il modulo e il backend non sono stati nuovamente collaudati per la 1.1. Nessuna nuova verifica economica dei contatori.
- La documentazione storica sotto questa sezione descrive prove precedenti; non usarla come dato aggiornato di affidabilità.

## Limiti della V0.5 (storico, ancora pertinenti ove applicabili)

Le nuove istruzioni riguardano il Core cross-system, il tutorial durante il gioco, gli infobox testuali, il Cultural Layer, il Design Lab e la continuità di campagna. Sono contratti operativi, non un motore deterministico: ChatGPT può non seguirli, dimenticare stato o applicare regole errate. La sola presenza del testo e i controlli locali non dimostrano l’efficacia in una partita.

| Ambito | Cosa resta da verificare |
|---|---|
| Avvio e prestazioni | Tempo reale alla prima scelta, costo dei caricamenti, fallback senza accesso al repository |
| Learn by Playing e infobox | Aiuti ridotti davvero quando non servono; distinzione OOC/IC senza spoiler o azioni involontarie |
| Regole e identità | Rispetto dell’edizione e delle procedure caratteristiche, eccezioni e assenza di contaminazioni fra sistemi |
| Stato persistente | Effetti sovrapposti, scadenze, gruppi, acquisti e premi senza duplicazioni; ripresa da checkpoint incompleti |
| Cultura e tono | Umorismo pertinente, senza stereotipi imposti, ripetizioni o modifiche meccaniche arbitrarie |
| Design Lab | Progettazione conversazionale, prove assistite e strumenti locali limitati per regole, calcoli, test e backup testuale. Nessuna garanzia di bilanciamento, originalità, assenza di spoiler, persistenza automatica o disponibilità degli strumenti su ChatGPT Free. Validazione indipendente non ancora eseguita: rilascio sperimentale per raccogliere evidenze. |
| Fonti | Livello universale senza upload obbligatori; livelli facoltativi solo con fonti autorizzate e realmente accessibili |

Il [registro SYSTEM-SUPPORT](SYSTEM-SUPPORT.md) è l’unica fonte pubblica delle edizioni ammesse e della confidence convenzionale. Questa non è una percentuale di regole corrette o una misura del divertimento. I riferimenti ad altri GDR nella [guida alla scelta](QUALE-GDR-SCEGLIERE.md) non equivalgono a supporto RAW completo. I nuovi profili hanno perimetri diversi e non dispongono di una percentuale convalidata; per i limiti specifici consulta il [catalogo](CATALOGO-GDR.md). I dati dei test storici qui sotto restano datati e non provano automaticamente le nuove istruzioni.

## In breve

| Cosa vuoi fare | Stato e limite da conoscere |
|---|---|
| **Giocare in chat con l'AI** | Supporto pubblico attuale: **ChatGPT**. Il percorso più provato è **D&D 5e 2014 / SRD 5.1**, soprattutto un giocatore, livello 1 e avventure testuali brevi. |
| **Costi e interruzioni** | **Nessun credito, token a consumo, tariffa per turno o abbonamento del Divertoscopio.** ChatGPT può avere piani a pagamento, limiti di utilizzo per modelli e strumenti e limiti di contesto. Nessuna garanzia di gioco infinito o senza pause. |
| **Usarlo come Master** | Più maturo per **preparare, analizzare e migliorare** le sessioni; l'assistenza continuativa in diretta a un tavolo complesso è ancora poco verificata. |
| **Giocare a D&D 2024 o Daggerheart™ (adapter sperimentale non ufficiale, SRD 2.0)** | Adapter candidati pubblicati, ma **non ancora validati quanto D&D 2014**. Per Daggerheart™ (adapter sperimentale non ufficiale, SRD 2.0) si applicano le condizioni e le attribuzioni riportate nelle [notice](THIRD-PARTY-NOTICES.md). |
| **Giocare in più persone** | È predisposta la modalità **HOSTED / SINGLE-CHAT**: una persona inoltra le azioni degli altri. Non equivale a chat collaborativa sincronizzata ed è poco validata con gruppi reali. |
| **Usare Gemini o Claude** | **Non supportati pubblicamente al momento** in base ai test effettuati; questo non dimostra che non possano funzionare in futuro. |
| **Aggiungere immagini, musica o mappe** | Possibili come integrazioni, soprattutto su richiesta; possono introdurre **attesa e attrito**, quindi il percorso standard privilegia il testo. |

**Cosa significa «ancora in test»:** la presenza di istruzioni e test tecnici nel repository non garantisce che l'AI rispetti sempre regole, memoria, ritmo e scelte. L'esperienza può variare in base a sistema di gioco, difficoltà, modello e durata della chat. La disponibilità dell'[Ultra-Garanzia](ULTRA-GARANZIA.md) segue **soltanto i suoi termini pubblicati** e non implica che tutte le partite saranno soddisfacenti.

**Perché il beneficio economico è reale ma circoscritto:** il Divertoscopio non inserisce un proprio pagamento a consumo fra una decisione e la successiva, né addebita l'assistenza ai Master. Non controlla però le condizioni di ChatGPT: l'account può avere un abbonamento, limiti sui modelli o sugli strumenti, messaggi di ripristino della disponibilità o problemi tecnici. I checkpoint [descritti nella guida](COME-OTTENERE-IL-MASSIMO.md) sono una procedura di ripresa, non un salvataggio garantito né un modo per superare i limiti di ChatGPT. Non attribuire a tutti i concorrenti un modello a crediti senza verificare ciascun prodotto.

Per le stime tecniche dei sistemi, consulta [SYSTEM-SUPPORT.md](SYSTEM-SUPPORT.md): **non sono percentuali di probabilità di divertimento**. Le evidenze dettagliate disponibili risalgono soprattutto ai test del **7–8 ottobre 2026**; questa riorganizzazione del testo **non costituisce una nuova validazione**.

<details>
<summary><strong>Leggi i dettagli tecnici, lo stato delle funzionalità e lo storico dei test</strong> (facoltativo)</summary>

## Fotografia storica — 8 ottobre 2026

Questa è la **fotografia storica del repository all'8 ottobre 2026**, distinta dagli esiti dei test di agosto/settembre riportati sotto. `IMPLEMENTATO` significa che le istruzioni e i controlli di comportamento sono disponibili su GitHub; `VALIDATO` richiede risultati osservati in partite indipendenti. Una suite documentale PASS **non** dimostra che ChatGPT eseguirà sempre quelle istruzioni.

| Funzionalità | Cosa è disponibile nel repository pubblico | Evidenza effettiva / limite oggi |
|---|---|---|
| **Gioca subito, anche «scegli tutto tu»** | Fast Bootstrap, generazione del PG giocabile, prima situazione con scelta reale, default SOLO e D&D 5e 2014 se pertinenti | **Un** avvio PLAYER clean-room osservato il 07/10/2026, **prima delle modifiche dell'08/10**: meno di 2 minuti dal primo menu alla fiction. Non è una garanzia di tempo per altri utenti o modalità; la configurazione «circa 1 minuto» non misura l'intero percorso |
| **Varietà dell'avventura iniziale** | Generazione privata di classi/specie legali, obiettivi, struttura dell'apertura e conflitti differenti, con controllo anti-cliché | Implementata 08/10; **non** validata su 20 chat nuove indipendenti. Nessuna garanzia di unicità fra chat senza storico condiviso |
| **Avventure e capitoli successivi** | H5A: obiettivo/domanda locale, segnali di risoluzione, epilogo e continuazione; separazione fra pausa, fine capitolo e fine campagna | Implementata 08/10; non ancora verificata in 5 avventure complete e 3 capitoli consecutivi. L'orizzonte **4–6 scene è solo indicativo per una prima mini-avventura originale**, non un limite universale |
| **Milestone del PG** | Per nuova avventura originale **Gioca subito → Scegli tutto tu** in D&D 5e 2014, `MILESTONE-STORY` come default, mantenuto nei capitoli seguenti; altre route 5e 2014 senza metodo/fonte restano XP | Implementata 08/10; una milestone narrativa **non** implica automaticamente un nuovo livello; trigger, registrazione persistente e level-up naturali richiedono actual play |
| **Continuità, checkpoint, XP e level-up** | Stato persistente, handoff, verifiche di fonte, punti di ripresa e possibilità di continuare dopo ogni unità significativa | Contratti presenti e precedente catch-up tecnico 1→3, ma progressione multi-capitolo, spellcaster complessi e ripresa dopo settimane non ancora dimostrati affidabili |
| **Supporto Master** | Analisi di problemi, preparazione rapida, miglioramento di avventure pubblicate (se fonte accessibile), situazioni, investigazione, PNG e strumenti mirati | Area più matura per preparazione/analisi; nessuna validazione generale come copilota che segue un tavolo umano complesso in tempo reale |
| **Indizi, struttura delle avventure e ricompense** | Rafforzamenti P0/P1: indizi per comprendere vs piste per proseguire, prep come delta, apertura giocabile, pattern opzionali di vittorie locali e premi significativi | Implementati 08/10 come contratti/pattern selettivi. Non sono importazioni di regole/ambientazioni proprietarie, né studi di efficacia con gruppi umani |
| **D&D 5e 2014 / SRD 5.1** | Adapter pubblico principale, con creazione del PG e regole/avanzamento specifici | È il sistema più testato ma soprattutto a **livello 1 / solo / chat**. Non garantisce tutte le interazioni del regolamento |
| **D&D 2024 / SRD 5.2.1 e Daggerheart™ (adapter sperimentale non ufficiale, SRD 2.0)** | Adapter pubblici separati e stress test statici/sintetici specifici | **Supporto candidato**, non equivalenza di affidabilità con 5e 2014; actual play esterno e campagne lunghe ancora insufficienti |
| **Multiplayer** | Modalità HOSTED / SINGLE-CHAT: un host umano inoltra le azioni degli altri; ownership, roster, segreti PG e dadi separati sono previsti | Contratto implementato, ma multiplayer con più esseri umani **non ancora validato**. Non promette una chat collaborativa sincronizzata fra account |
| **Immagini, musica, mappe e VTT** | Default TEXT-FIRST; immagini eventualmente su richiesta, strumenti/idee per il Master quando utili | Generazione media e integrazioni sincronizzate non convalidate come esperienza senza attrito; nessun VTT sincronizzato end-to-end validato |
| **Funzionalità V0.4** | Dieci capacità candidate di stato/continuità, relazioni, salienza, split-party e aggiornamento delle minacce, più ricerca supplementare | **Implementate ma non human-validated**. Rischi specifici nell'ultima sezione di questo documento |

**Piattaforme:** il progetto dichiara attualmente supporto pubblico **solo per ChatGPT**. I fallimenti Gemini/Claude riportati nei test precedenti sono **osservazioni datate di specifiche prove**, non dimostrazioni che quelle piattaforme non possano mai funzionare.

**Stato del supporto:** le funzionalità implementate non sono necessariamente validate in sessioni indipendenti. I limiti attuali sono descritti in questo documento; le stime indicative per sistema sono in [SYSTEM-SUPPORT.md](SYSTEM-SUPPORT.md) e non rappresentano probabilità di successo.

DA QUI IN POI — DETTAGLI DI APPROFONDIMENTO

Stato: pubblico per tester / sperimentale  
Versione alla data della ricognizione storica: Public Stress Test V0.3 / V0.4 Candidate  
Prima ricognizione dettagliata: 18/09/2026  
**Verifica tecnica storica delle capacità: 08/10/2026** (nuove capacità e suite statiche; NON nuova validazione di actual play). **Revisione espositiva: 24/10/2026**, senza nuove verifiche funzionali.  
Le date precedenti nelle sezioni tecniche indicano quando una specifica prova è stata effettuata, non la data dell'ultima versione.

SCOPO  
Questo documento evita di confondere “progettato per supportare” con “testato abbastanza da prometterlo”. Il Public Stress Test deve dichiarare apertamente ciò che sappiamo, ciò che abbiamo testato solo in parte e ciò che non è ancora validato.

1. PERIMETRO CONSIGLIATO — PLAYER  
Il percorso Player del Public Stress Test è più maturo quando viene usato con:  
- D&D 5e 2014 / SRD 5.1;  
- personaggi di livello 1;  
- solo-player o solo/duet con compagni gestiti dall'AI;  
- play-by-chat prevalentemente testuale;  
- onboarding Gioca Subito / Personalizza Prima;  
- sessioni brevi o capitoli iniziali con complessità moderata.

Questo NON significa che altri casi non funzionino. Significa che non disponiamo ancora di dati sufficienti per presentarli come supporto validato.

2. PERIMETRO CONSIGLIATO — MASTER  
Il percorso Master è più maturo per:  
- preparazione rapida di una sessione;  
- diagnosi di un problema concreto al tavolo;  
- brainstorming/design review con budget di tempo;  
- miglioramento/adattamento di un'avventura;  
- gestione di problemi come pacing, giocatore annoiato, PvP non voluto, retcon, organizzazione, PNG, musica, oggetti di scena e strumenti;  
- uso del Kit di sopravvivenza come guida autonoma interrogabile dall'AI.

Non è ancora validato come copilot live avanzato che segue in tempo reale un intero tavolo umano complesso.

3. D&D 2024 / SRD 5.2.1 — ADAPTER CANDIDATO, NON VALIDATO A DOVERE  
È disponibile un adapter candidato separato in `adapters/5e-srd521/`, basato sullo SRD 5.2.1. Questo aiuta a isolare le regole D&D 2024 da quelle 2014, ma NON equivale a una validazione esterna o a un actual play sufficiente. Il Public Stress Test deve evitare di presentare D&D 2024 come equivalente al supporto SRD 5.1 finché i test non lo giustificano.

4. LEVEL-UP — TEST PARZIALE  
È stato eseguito un primo catch-up tecnico dal livello 1 al 3 durante il Pilot 0, che ha fatto emergere e correggere problemi reali su checkpoint di avanzamento, ownership delle scelte di build e metodo dei PF. Questo NON valida ancora la progressione completa: restano da stressare level-up naturali durante il gioco, più passaggi consecutivi, multiclassing reale, ASI/talenti, spellcaster complessi, continuità delle risorse e gioco prolungato dopo il level-up.

**Aggiornamento 08/10/2026 — novità pubbliche ancora da validare in actual play.** In D&D 5e 2014/SRD 5.1, solo una nuova avventura originale avviata dal percorso GIOCA SUBITO con delega completa «scegli tutto tu» usa ora MILESTONE-STORY come default; gli altri percorsi non ereditano automaticamente questa impostazione. I traguardi narrativi non producono automaticamente level-up. Il nuovo H5A prepara e riconosce la conclusione di avventure e capitoli successivi, preservando pause e progressione. **Sono contratti implementati e controllati staticamente, non risultati di gioco completo indipendente:** resta possibile che il modello dimentichi la milestone, allunghi una storia, salti l'handoff o perda continuità. La varietà degli inizi e la latenza reale della configurazione non sono garantite. Verificare con trascrizioni prima di presentare queste capacità come affidabili.

5. LIVELLI MEDIO/ALTI — NON TESTATI A DOVERE  
Non sono stati stressati seriamente:  
- personaggi di medio/alto livello;  
- molte feature simultanee;  
- spell e capacità complesse;  
- encounter ad alta densità tattica;  
- gestione di risorse molto numerose;  
- interazioni rare o edge case avanzati.

6. MULTIPLAYER REALE — HOSTED / SINGLE-CHAT IMPLEMENTATO, ACTUAL PLAY ANCORA OPEN  
**Ultima verifica di piattaforma documentata in questo progetto: 26/09/2026 (dato storico, non una verifica rinnovata l'08/10).** La modalità multiplayer pubblicamente dichiarata dal Divertoscopio resta HOSTED / SINGLE-CHAT. Non presumere che più account scrivano sincronicamente nella stessa conversazione senza una nuova verifica della capability.

OpenAI ha iniziato il ritiro delle Group Chat dal 9 luglio 2026: non è più possibile crearne di nuove, convertire una conversazione in Group Chat o far entrare nuovi partecipanti tramite invite link. I **progetti condivisi** permettono ai membri di vedere il contesto e creare/diramare chat, ma la documentazione corrente specifica che le chat non vengono modificate collaborativamente e sincronicamente. Un normale link di condivisione della conversazione non va quindi trattato come trasporto multiplayer sincronizzato. Inoltre, gli account OpenAI sono destinati all'uso individuale: il Divertoscopio non deve chiedere né suggerire la condivisione di credenziali.

Fonti ufficiali correnti:
- OpenAI — [Retiring group chats in ChatGPT](https://help.openai.com/en/articles/12703475-retiring-group-chats-in-chatgpt)
- OpenAI — [Projects in ChatGPT](https://help.openai.com/en/articles/10169521-projects-in-chatgpt)
- OpenAI — [OpenAI Account Sharing Policy](https://help.openai.com/en/articles/10471989-openai-account-sharing-policy)
- OpenAI — [Sharing conversations and scheduled tasks in ChatGPT](https://help.openai.com/en/articles/7925741-sharing-conversations-and-scheduled-tasks-in-chatgpt)

### Modalità pubblica corrente: HOSTED / SINGLE-CHAT
Un solo **host umano** gestisce la conversazione ChatGPT dal proprio account. Gli altri giocatori possono essere presenti:
- allo stesso tavolo;
- in chiamata/voice;
- in un canale esterno;
e comunicano all'host le proprie azioni, tiri e decisioni. L'host inoltra input attribuiti e rende disponibile al gruppo l'output pertinente.

Il runtime mantiene:
- roster stabile giocatore -> PG;
- ownership separata;
- fonti dadi per-player/per-PG;
- `PLAYER_VISIBLE != PC_KNOWN`;
- Shared Decision Commit Window;
- gestione di PG assenti/silenziosi;
- party split / spotlight;
- guardrail PvP.

Questa modalità hosted **è implementata ma non è ancora validata a sufficienza con più giocatori umani contemporaneamente**. Restano da testare in actual play:
- chiarezza del roster giocatore -> PG e attribuzione delle azioni;
- attrito introdotto dall'host come relay;
- equità del tempo di scena;
- conflitti tra intenti e costo del Shared Decision Commit Window;
- party split;
- votazioni/decisioni di gruppo;
- persone con preferenze incompatibili;
- conversazioni sovrapposte nel canale umano;
- leak OOC -> IC / metagaming involontario;
- privacy e profili separati;
- preferenze dadi differenti per giocatore;
- rischio che l'host o l'AI favoriscano un giocatore;
- fun, clarity, latency e Desire to Return del gruppo.

### Privacy / metagaming
La modalità hosted non fornisce di per sé segreti player-to-player. Se l'host o uno schermo condiviso espongono un testo a più giocatori, ciò che i giocatori vedono resta separato da ciò che i rispettivi PG conoscono. Se servono veri segreti tra giocatori, è necessario un canale privato realmente disponibile e concordato; in assenza di tale canale il sistema non deve fingere privacy.

### Capability futura
Se ChatGPT o un'altra piattaforma supportata introdurranno nuovamente una vera conversazione collaborativa same-chat, il Divertoscopio può riabilitare quel trasporto soltanto dopo una verifica corrente della capability e nuovi test. `MULTIPLAYER ENGINE IMPLEMENTED` ≠ `COLLABORATIVE TRANSPORT AVAILABLE` ≠ `HUMAN ACTUAL-PLAY VALIDATED`.

7. HUMAN MASTER + AI COPILOT LIVE AVANZATO — NON VALIDATO  
Il Kit e il percorso Master aiutano in preparazione e diagnosi. Non è ancora stato stressato seriamente l'uso con un Master umano che, durante una sessione dal vivo, chiede in tempo reale all'AI:  
- regole;  
- tattiche;  
- reazioni dei PNG;  
- metagame privato;  
- gestione segreti;  
- correzioni dinamiche;  
mentre il tavolo continua a giocare.

8. LIVE TABLE ≠ PLAY-BY-CHAT  
Giocare dal vivo produce elementi che una chat testuale non replica automaticamente:  
- mappe e griglie;  
- miniature;  
- musica e soundscape;  
- voce, gestualità, postura e ritmo fisico;  
- oggetti di scena reali;  
- sguardi, reazioni e feedback sociale immediato;  
- gestione simultanea di più persone.

Una chat può integrare parte di questi elementi, ma il costo principale è il maggiore tempo di attesa.

9. MEDIA DURANTE IL PLAY — TRADE-OFF QUALITÀ/LATENZA NON VALIDATO  
In una normale chat testuale il tempo di risposta dipende dalla piattaforma e dal tipo di richiesta. Se durante ogni scena si generano anche immagini, mappe, audio o altri asset, il tempo di risposta può aumentare sensibilmente.

Il runtime usa **TEXT-FIRST**: immagini statiche solo su esplicita richiesta, nessuna generazione automatica. Preferenze di stile non costituiscono consenso a nuove immagini. L'eventuale tempo di generazione e la coerenza visiva dipendono dalla piattaforma.

10. IMMAGINI DURANTE LE SCENE — VALIDAZIONE ANCORA APERTA
Le [istruzioni per immagini su richiesta](IMMAGINI-SU-RICHIESTA.md) mantengono il testo autorevole e il gioco indipendente dalle immagini. Restano da verificare divertimento, latenza e rispetto del confine `GENERATED MEDIA ≠ CANON` in partite indipendenti.

11. MUSICA DURANTE LE SCENE — NON VALIDATA COME AUTOMAZIONE  
La musica è un ottimo strumento per un Master umano, ma non è ancora testato un sistema automatico affidabile che trovi/selezioni/cambi musica durante il gioco in chat senza creare attrito o ritardi.

12. VTT / MAPPE / GRIGLIE — NON VALIDATI  
Roll20, Foundry, Owlbear Rodeo e altri VTT possono amplificare l'esperienza, ma l'integrazione sincronizzata AI ↔ mappa ↔ stato ↔ combattimento non è parte validata del Public Stress Test V0.3.

13. PIÙ MODELLI / PIÙ PIATTAFORME / PIÙ MODALITÀ DI RISPOSTA — NON SUPPORTATI NELLA VERSIONE CORRENTE  
La versione pubblica corrente è ottimizzata e supportata **solo su ChatGPT**. Il supporto multipiattaforma resta un obiettivo futuro, non una capacità corrente.

**Gemini:** il bootstrap dal solo link GitHub non è risultato affidabile; nel test reale Gemini ha trattato il repository come vuoto/inaccessibile quando in realtà il problema era l'accesso. Sono stati esplorati percorsi alternativi, incluso un setup con Gem dedicata e archivio di conoscenza esterno, ma richiedono troppo attrito rispetto all'avvio desiderato `link + Iniziamo`.

**Claude:** il bootstrap ha permesso di iniziare, ma nel test reale sono comparsi errori e il limite di capacità/messaggi della conversazione è stato raggiunto dopo pochi scambi. L'avventura/interazione è quindi diventata impraticabile e la piattaforma ha imposto circa 6 ore di attesa prima di poter continuare.

Queste sono osservazioni di prodotto sul comportamento testato, non una diagnosi tecnica definitiva né una dichiarazione che Gemini o Claude non possano essere supportati in futuro.

Una AI o modalità con maggiore capacità di ragionamento/contesto può comportarsi diversamente da una modalità orientata principalmente alla velocità. Il Divertoscopio non richiede come prerequisito una modalità “avanzata”, un piano specifico o istruzioni personalizzate dell'account, e il setup normale scelto spontaneamente dall'utente resta parte valida del Public Stress Test.

Se durante l'uso emergono errori ripetuti o forte insoddisfazione, il sistema può proporre una volta, quando disponibile, di privilegiare qualità/coerenza/ragionamento rispetto alla velocità. Questa escalation è opzionale e non cancella il failure già osservato: non attribuire retroattivamente il problema all'utente perché aveva scelto una modalità veloce/default.

Le istruzioni personalizzate possono cambiare il comportamento del modello o entrare in conflitto con altre istruzioni; vanno quindi considerate una variabile opzionale, non un requisito per ottenere assistenza valida.

14. GDR NON-5E — CORE INDIPENDENTE DAL SISTEMA, SUPPORTO NON ANCORA VALIDATO OVUNQUE  
Il Core non dipende da uno specifico GDR, da un singolo regolamento o da un particolare meccanismo di risoluzione e può essere adattato a d20, d10, d6, pool di dadi, carte, token, giochi senza dadi o altri meccanismi. Il vertical 5E/SRD 5.1 resta quello con più uso reale accumulato. Questa flessibilità progettuale NON significa accuratezza già validata su tutti i sistemi.

14A. ADAPTER CANDIDATO SRD 2.0 — TEST ESTERNO APERTO  
Il Divertoscopio dispone di un adapter sperimentale non ufficiale per Daggerheart™, basato sullo SRD 2.0, sulle errata ufficiali e sulle procedure originali del progetto.

Il supporto è disponibile nel **Public Stress Test** e continua a essere migliorato sulla base delle criticità individuate e dei feedback raccolti.

L'affidabilità non è ancora stata validata sufficientemente attraverso partite indipendenti, campagne lunghe e utilizzo esteso da parte di giocatori e Master esterni.

L'adapter utilizza come riferimento pubblico lo SRD 2.0 e le errata ufficiali pertinenti. Il supporto resta sperimentale e NON equivale a una validazione esterna. Restano da verificare:
- actual play di giocatori terzi;
- Master umani che lo usano in preparazione e durante sessioni reali;
- clean-room su più modelli/piattaforme;
- campagne lunghe;
- tavoli numerosi;
- edge case rari e uso esteso di supplementi.

Il repository pubblico NON ripubblica Campaign Frame o altro testo proprietario non qualificato come Public Game Content. Quando una sessione richiede quel materiale, l’AI deve lavorare sulla fonte legalmente disponibile all’utente.

15. COMBATTIMENTO — TEST PARZIALE  
Il combattimento è stato provato, ma non abbastanza per dichiarare valida ogni combinazione di:  
- tattica ambientale;  
- tempo/pressione;  
- encounter complessi;  
- gruppi numerosi;  
- livelli alti;  
- molte condizioni/abilità simultanee.

16. MEMORIA / RIPRESA — TEST PARZIALE  
Snapshot e PAUSE & RESUME sono stati progettati e usati. Resta da validare quanto bene funzionano dopo settimane/mesi, su campagne lunghe e fra modelli/chat differenti.

17. AVVENTURE COMMERCIALI  
Per dettagli scena-per-scena l'AI deve avere accesso a materiale che l'utente può legalmente fornire/utilizzare. La conoscenza generale o le discussioni pubbliche non devono essere spacciate per precisione canonica verificata.

18. DIVERTOSCOPIO È ANCORA UN BRAND IN TEST  
Il posizionamento pubblico adottato il 24/10/2026 è «Il Divertoscopio è il primo strumento italiano per il GDR semplice, con l’Ultra-Garanzia del Prezzo Negativo.» «GDR semplice» indica minore attrito nei GDR da tavolo esistenti, non un nuovo regolamento. La comprensione spontanea della categoria e l'anteriorità implicita in «primo» non sono ancora convalidate da evidenze indipendenti: non presentare il naming come marchio registrato né il primato come provato.

19. ULTRA-GARANZIA — PUBLIC STRESS TEST, NON PROVA DI PERFORMANCE  
La presenza dell'Ultra-Garanzia e del suo simbolico indennizzo reputazionale dimostra che il progetto accetta una conseguenza economica sul fallimento dichiarato; non dimostra da sola che il prodotto aumenti il divertimento. La prova viene da uso reale, feedback, riuso, voglia di tornare a giocare, casi e iterazioni.

20. UTENTI ESTERNI — È PROPRIO CIÒ CHE STIAMO TESTANDO  
I test interni hanno prodotto segnali utili, ma non esiste ancora un volume sufficiente di casi terzi. Il Public Stress Test apre l’uso autonomo senza invito proprio per raccogliere evidenza indipendente su onboarding, fun, Desire to Return, correction burden, uso Master e failure reali.

REGOLA DI COMUNICAZIONE  
Se qualcosa non è stato validato:  
NON inventare sicurezza.  
NON nasconderlo.  
NON svilupparlo preventivamente solo per poter dire che esiste.

Dichiarare il limite, raccogliere evidenza e promuovere la capacità soltanto quando i test lo giustificano.

---

## V0.4 Candidate — limiti specifici (stato pubblico ricontrollato 08/10/2026)

Le dieci capacità V0.4 sono **implementate ma non human-validated**.

Rischi aperti:
- ricombinazione di stato troppo aggressiva può sembrare retcon;
- salience promotion può sovra-pesare dettagli momentaneamente divertenti;
- recap contestuale può fare knowledge leakage se la provenance è errata;
- split-party prolungato può aumentare spotlight debt e latency;
- threat-model update può diventare auto-ottimizzazione o onniscienza;
- relational persistence può irrigidire dinamiche che il tavolo considera concluse;
- suspicion-debt mitigation può appiattire paranoia/horror se applicata fuori contesto;
- callback scope può essere classificato male;
- sidecast può sottrarre troppo spotlight o trasferire informazioni non dovute.

Questi rischi vanno verificati con actual play, correction burden, FUN e Desire to Return. **STATIC PASS ≠ VALIDATED.**

</details>

## Orientamento testuale
Posizioni, porte, collegamenti e distanze note sono mantenuti nel canone testuale, con le regole del sistema. Non si promettono precisione geometrica automatica, rendering interattivo, sincronizzazione VTT o persistenza segreta fra chat. Le immagini richieste sono solo illustrative.

## Aggiornamento narrativo 05/12/2026 — istruzioni implementate, test aperti

La regia multisensoriale è un contratto di istruzioni, non un motore percettivo o una misura di immersione. Pertinenza, continuità, accessibilità, agency, spoiler, lunghezza delle risposte e latenza effettiva restano da verificare in chat indipendenti e actual play; nessun aumento del divertimento è attestato.

Il contratto CORE integra scene giocabili, aiuto adattivo e conseguenze emergenti; il protocollo CHASE è on-demand, con routing distinto 2014/2024. La disponibilità delle procedure ufficiali dipende da fonte ed edizione consentite, non si promette copertura DMG completa né si ripubblicano tabelle non autorizzate. In assenza di procedura verificabile si può usare solo il ruleset noto o una variante originale/ruling concordato e dichiarato. Audit statico e dry-run di progettazione documentati in [tests/NARRATIVE-CHASE-AUDIT.md](tests/NARRATIVE-CHASE-AUDIT.md). I test indipendenti in chat, latenza, memoria e actual play descritti in [tests/NARRATIVE-CHASE-REGRESSION.md](tests/NARRATIVE-CHASE-REGRESSION.md) restano aperti; nessun punteggio umano attribuito. La persistenza di thread segreti fra chat è condizionata alla disponibilità reale di uno stato autorizzato separato; il checkpoint del giocatore resta senza spoiler. Nessuna modifica a confidence, garanzia, modalità di supporto o stato di validazione.

## Reliability & Continuity — validazione aperta
Integrità V0.2 e Math Lab esteso sono strumenti sperimentali su richiesta, non un motore completo di gioco. La verifica locale di input, replay e calcoli non prova correttezza RAW, autenticazione, casualità verificabile da terzi o persistenza tra chat. L'indice fonti non contiene manuali e non certifica licenze. Le istruzioni Homebrew e Master Craft richiedono validazione comportamentale. Nessun benchmark ChatGPT o actual play indipendente attribuito a questo aggiornamento.

Il consolidamento aggiunge ingresso autorizzato di attori, correzioni esplicite del canone, archivio privato compresso e audit on-demand; non elimina il limite del journal, non cifra i dati e non garantisce memoria segreta fra chat. Modelli probabilistici multi-azione e Monte Carlo richiedono policy esplicite; il validatore homebrew non certifica regole o bilanciamento. Il lookup di sezioni locali non è un corpus di manuali.

## Insegnamento proattivo — validazione aperta
Il contratto TUTOR-QUICKSTART-P0 e i richiami degli adapter sono istruzioni sperimentali, non un motore eseguibile o prova di fedeltà RAW. Un precedente playtest 7th Sea ha rilevato omissioni di approcci, tipo di sequenza, risorse e capacità; le correzioni documentali non dimostrano che il modello le applichi sempre. I casi in [tests/QUICKSTART-TEACHING-REGRESSION.md](tests/QUICKSTART-TEACHING-REGRESSION.md) devono essere provati in chat indipendenti; misurare anche latenza e numero di correzioni necessarie. Nessuna estensione di supporto, diritti o percentuali.

## V0.6 — limiti aggiuntivi
La V0.6 introduce dati strutturati selettivi per poche procedure Blades 2017/SRD, preflight di finestre senza mutare stato, checkpoint locali del Journal con contesto fornito, proiezioni di dichiarazioni e nuove istruzioni di gioco. Gli strumenti non sono integrazione automatica nella chat, autenticazione, verifica della verità di un fatto, database a grafo o motore RAW. L'archivio locale conserva versioni e patch verificate, ma non elimina i limiti del Journal vivo (4.096 eventi, 8 MB, 512 voci per categoria); la rotazione live oltre quei limiti non è ancora implementata. Un file verificato localmente non prova persistenza su Drive o disponibilità in una chat diversa. I dati non migrati nel Journal sono descritti dal contesto fornito e non verificati semanticamente. La rilettura di una dichiarazione non dimostra che sia vera. Le percentuali convenzionali nel registro non misurano accuratezza, divertimento o gioco autonomo. La riduzione degli errori, TtFP, latenza e gradimento in nuove chat restano da misurare; nessun benchmark indipendente o playtest umano rivendicato per la V0.6. Nessun cambiamento a garanzia, licenze o perimetro dei GDR.

## Maximum Lawful Assistance — limiti operativi
Le nuove guide indipendenti, i repertori di approfondimento e le istruzioni ontologiche ampliano le procedure del progetto, non la concessione di diritti sui giochi. La scelta delegata del sistema resta condizionata alla modalità disponibile: una route assistita non è una promessa di AI Master autonomo. Il controllo offline del percorso verifica coerenza, non permessi, esperienza di gioco o effettiva esecuzione in ChatGPT. Le guide di ambientazione assistono il tavolo a partire da dati consentiti, non contengono una riproduzione integrale del canone. Il manifest mantiene il caricamento minimo; prestazioni, sessioni conversazionali e gradimento vanno verificati separatamente.
