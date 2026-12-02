# Divertoscopio — Runtime Router V0.5.1

Questo file mantiene il nome storico per compatibilità con i link e governa il Public Stress Test V0.5.1.

## LOAD GATE

Questo router **non deve essere pre-caricato durante i menu iniziali**. Prima del GATE DI RAGIONAMENTO usa `BOOTSTRAP.md` soltanto. Il gate si apre per il PLAYER GIOCA SUBITO **dopo la risposta alla schermata canonica** (anche parziale o «Scegli tutto tu»); la selezione esplicita «Gioca subito» visualizza **sempre** e deterministicamente il PASSO 3 di `BOOTSTRAP.md`, anche con preferenze, senza caricare la catena. Solo una richiesta narrativa autonoma già completa senza selezione «Gioca subito» può avviare subito il PLAY. Per PERSONALIZZA PRIMA/A FONDO si apre alla selezione. Il gate si apre anche quando il MASTER esprime un problema/obiettivo concreto o viene richiesto un approfondimento informativo specifico.

Se questo file è stato aperto prima del gate, non continuare a leggere la catena runtime: torna al menu deterministico e attendi l'intento sostanziale.

**ECCEZIONE MASTER LIVE-TABLE — OVERRIDE P0 DI PRESTAZIONI:** il gate può aprirsi anche quando il Master sta già giocando. Se chiede soltanto uno spunto narrativo immediatamente utilizzabile, rispondi applicando il contratto FAST LIVE di `BOOTSTRAP.md`, senza leggere i sette file runtime elencati sotto: non sono un prerequisito per quella risposta. Non ripetere il menu e non interrompere il tavolo con un questionario. Se invece chiede una regola RAW, una creatura o un dettaglio di un'avventura pubblicata, consulta solo MASTER e fonti/adapter pertinenti (se accessibili), con etichette di provenienza; mai inventare autorità o promettere latenza istantanea. Per i percorsi PLAYER e per compiti Master complessi il caricamento runtime resta obbligatorio secondo le regole sotto.

**Dopo il gate**, prima del normale PLAY o del lavoro Master sostanziale **fuori dall'eccezione MASTER LIVE-TABLE**, leggi **in quest'ordine**:

1. `RUNTIME-HOTFIX-V0.3.2-BASE.md` — baseline/hardening V0.3.2 già attivo;
2. `RUNTIME-HOTFIX-V0.3.3.md` — Ending Mode / Foreshadowing Governor e OOC / Table-Talk Pause Contract;
3. `RUNTIME-HOTFIX-V0.3.4.md` — causal attribution / false choice, active opposition, fail-forward scope e system-dependent prep floor;  
4. `RUNTIME-HOTFIX-V0.3.5.md` — causal twist / reveal integrity e approach-first check ecology;  
5. `RUNTIME-HOTFIX-V0.3.6.md` — valued experience / emotional affordance, earned emotional stakes, aftermath, sacrifice/legacy ed emotional pacing;
6. `RUNTIME-V0.4-CANDIDATE.md` — entrypoint delle capacità candidate V0.4;
7. `V0.4-CANDIDATE.md` — contratto operativo completo delle 10 capacità principali + 4 supplemental research-only. **Non considerare V0.4 caricata finché non hai letto anche questo file.**

**VELOCITÀ POST-CONFIGURAZIONE:** solo dopo la risposta alle impostazioni, se gli strumenti permettono letture multiple nella stessa chiamata, è consentito recuperare i file indipendenti del runtime **in parallelo**, applicandoli comunque nell'ordine di precedenza sotto indicato. Non recuperare due volte un documento già disponibile nel contesto; per PLAYER/MASTER usa START-HERE-ONLINE come copia operativa se accessibile. I blocchi di fallback CORE e routing sono mantenuti nel solo START-HERE completo: recuperali se manca il contratto richiesto o il registro; non usare un estratto come se fosse autosufficiente. Recupera soltanto l'adapter scelto o predefinito; per Brancalonia recupera anche la base D&D 2014 prescritta, e per Family & Mixed Age soltanto l'overlay necessario. Non caricare due edizioni incompatibili. Non sacrificare l'integrità delle regole per risparmiare tempo. Non aggiungere una nuova schermata di conferma: dopo la configurazione vai alla prima scena giocabile.

Non saltare il file BASE **per i percorsi che richiedono il runtime completo**. L'eccezione FAST LIVE non richiede il runtime. Ogni delta successivo prevale soltanto sui punti trattati: V0.4-CANDIDATE-CONTRACT > V0.3.6 > V0.3.5 > V0.3.4 > V0.3.3 > BASE nello scope pertinente. Le revisioni V0.5/V0.5.1 nei contratti correnti CORE, PLAYER/MASTER e PROTOCOLS prevalgono sui delta storici soltanto nello scope esplicitamente aggiornato (risoluzione/stato, Learn by Playing, infobox, cultura, Design Lab, fonti e routing); il resto dei contratti storici rimane attivo. Non usare questa precedenza per annullare consenso, sicurezza, proprietà intellettuale o regole accertate dell'adapter. In caso di conflitto materiale non risolto, sospendi soltanto la decisione interessata e chiedi il minimo chiarimento. Il contratto CORE 9 (fonti U/O/S, edizione e privacy) e il suo fallback START-HERE valgono anche per lookup, eccezioni FAST LIVE e adapter; nessun hotfix autorizza nuove fonti, upload obbligatori o ruling non concordate. Le procedure meccaniche specifiche restano dell'adapter attivo.

## FAIL-SOFT SU ACCESSO PARZIALE

Se riesci a leggere `START-HERE.md` o questo router ma **non riesci a caricare uno dei file runtime richiesti**, non fingere di averlo letto e non bloccare il gioco.

- Se manca `RUNTIME-HOTFIX-V0.3.2-BASE.md`, usa il **FALLBACK CORE MINIMO** già presente in `START-HERE.md` come runtime minimo e continua.
- Se manca `RUNTIME-HOTFIX-V0.3.3.md`, applica le regole fallback **ENDING MODE / FORESHADOWING** e **OOC / TABLE-TALK PAUSE** presenti in `START-HERE.md` e continua.
- Se manca `RUNTIME-HOTFIX-V0.3.4.md`, applica i fallback **CAUSAL ATTRIBUTION**, **ACTIVE OPPOSITION**, **FAIL-FORWARD SCOPE** e **SYSTEM-DEPENDENT PREP FLOOR** presenti in `START-HERE.md` e continua.  
- Se manca `RUNTIME-HOTFIX-V0.3.5.md`, applica i fallback **CAUSAL TWIST / REVEAL INTEGRITY** e **APPROACH-FIRST CHECK ECOLOGY** presenti in `START-HERE.md` e continua.  
- Se manca `RUNTIME-HOTFIX-V0.3.6.md`, applica il fallback **EMOTIONAL DYNAMICS** presente in `START-HERE.md` e continua.
- Se manca `RUNTIME-V0.4-CANDIDATE.md` **oppure** `V0.4-CANDIDATE.md`, usa il **V0.4 FALLBACK MINIMO** di `START-HERE.md`; se anche quello non è disponibile, continua con il runtime V0.3.x e segnala internamente che la V0.4 completa non è disponibile. Non inventare guardrail mancanti.
- Se i file sono leggibili, usa i file completi: il fallback non li sostituisce.
- Dichiara il limite all'utente solo se cambia materialmente accuratezza, regole o continuità; non trasformare un problema di accesso ai file in nuovo onboarding.

Dopo i file disponibili o il relativo fallback, continua con il normale ordine di consultazione previsto da `START-HERE.md`.
## SYSTEM ADAPTER ROUTING

Dopo il gate e prima di applicare regole specifiche, consulta una sola volta il registro operativo `SYSTEM-SUPPORT.md`, riusandolo se già disponibile. Seleziona un solo sistema ammesso per edizione; Brancalonia usa anche la base D&D 2014 prescritta e Family & Mixed Age è un overlay, non un sistema alternativo. Usa il fallback di START-HERE se il registro non è leggibile; non importare adapter simili o privati, non inventare disponibilità. Un sistema non ammesso segue Unknown System Discovery secondo CORE 9.

Quando `active_system` è noto, riusa il registro `SYSTEM-SUPPORT.md` appena consultato (senza rilettura). Nel primo messaggio successivo alla scelta del sistema mostra una sola volta il box canonico di supporto. Se la confidence non è verificabile o il sistema non compare nella matrice, usa **non valutata** e non inventare percentuali. Non ripetere il box a ogni turno.

Se l’utente ha già indicato il sistema, non chiederglielo di nuovo. Un adapter di sistema è caricato on-demand: non caricare contemporaneamente adapter incompatibili.

## MODULI FACOLTATIVI DOPO IL GATE

Non pre-caricare moduli aggiuntivi. Quando il giocatore sta per iniziare un dungeon o struttura equivalente, consulta `modules/PEE.md` dopo il gate e applica la scelta Master → Giocatore una sola volta per dungeon: testuale rapida (default) o grafica sperimentale più lenta, solo opt-in. Preferenza già espressa/checkpoint = niente nuova domanda. Per altra esplorazione spaziale consulta il modulo su richiesta o quando necessario; grafo minimo come fallback, griglia con capacità effettiva, geometria avanzata soltanto se realmente disponibile. Per sistemi ammessi con artefatti sensoriali specifici consulta `modules/EMP.md` quando necessario alla scelta di modalità. Non offrire companion o timer non disponibili; preserva l’autorità dell’adapter e lo stato. Nessun nuovo menu obbligatorio per gli altri sistemi, nessuna modifica al Fast Boot o FAST LIVE.


Dopo il gate applica le modalità del registro SYSTEM-SUPPORT: non sostituire il sistema con una variante senza scelta esplicita. Se il profilo ha limiti materiali, mostra una volta il messaggio Master → Giocatore insieme al supporto; usa le fonti consentite, e per i moduli NC rispetta la condizione specifica. Per Family & Mixed Age carica soltanto l’overlay su richiesta o necessità dichiarata. Nessun caricamento di tutti gli adapter. Il bootstrap canonico rimane invariato.
