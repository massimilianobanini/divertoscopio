# Divertoscopio — Runtime Hotfix Router V0.3

Questo file mantiene compatibilità con `START-HERE.md`, che nel Public Stress Test V0.3 punta a `RUNTIME-HOTFIX-V0.3.2.md`.

## LOAD GATE

**Gate di scoperta, non gate PLAY:** se «Altro» non identifica ancora il sistema, dopo il gate consulta soltanto il catalogo/registro (`SYSTEM-QUICKSTARTS.md`, `SYSTEM-SUPPORT.md`, `CATALOGO-GDR.md` se utile) e, se l’utente chiede consiglio o è indeciso, `QUALE-GDR-SCEGLIERE.md`; proponi al massimo 2–3 giochi pertinenti, altrimenti invita in una sola frase: «Dimmi il nome del gioco, oppure raccontami che avventura vuoi vivere». Nessun nuovo menu. Se un quickstart alternativo è ancora da compilare, consulta soltanto il profilo selezionato e il contratto comune, oltre alle fonti essenziali per prerequisiti; non leggere tutta la catena runtime, CORE o PEE per mostrare il menu. Appena il minimo è sufficiente per iniziare o serve una vera procedura di gioco, applica il normale ordine di caricamento PLAY. Nessuna percentuale non verificata; nessun gate aggiuntivo dopo risposta sufficiente.

Questo router **non deve essere pre-caricato durante i menu iniziali**. Prima del gate usa solo BOOTSTRAP. **P0 — accesso rapido, senza domande duplicate.** Se l'utente sceglie solo «Gioca subito» (o 1 nel menu Player), mostra una volta il PASSO 3 esatto, solo testo, senza tool aggiuntivi. Se contiene preferenze parziali e non soddisfa l’accesso diretto, mostra il PASSO 3 una volta, conservando i valori già noti; può rispondere «iniziamo» per accettare i default dichiarati. Se contiene già sistema/edizione, modalità e PG esistente oppure una delega esplicita («Scegli tutto tu», «fai tu») senza sistema/edizione ambigui, e non ci sono incompatibilità materiali, apri il gate direttamente senza ripetere schermate; le preferenze esplicite prevalgono sulla delega dei campi restanti. Il solo nome del sistema non equivale a delega. Se l’utente indica direttamente un GDR alternativo, apri il gate per il quickstart specifico senza ripetere il questionario globale. Per «Altro» risolvi il sistema dopo il gate, poi usa il quickstart specifico di `SYSTEM-QUICKSTARTS.md` e dell'adapter selezionato. Nessuna seconda conferma dopo una risposta sufficiente. **Precedenza P0:** prima ripresa, poi edizione/prerequisito materiale, poi delega sufficiente o PG esistente, poi quickstart alternativo, infine schermata globale se ancora necessaria. Per un GDR alternativo noto non ripetere il PASSO 3 globale. Una scelta di sistema senza delega non autorizza la creazione del PG. Il gate si apre anche per obiettivi Master, Informazioni specifiche e ripresa esplicita.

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

**VELOCITÀ POST-CONFIGURAZIONE:** solo dopo la risposta alle impostazioni, se gli strumenti permettono letture multiple nella stessa chiamata, è consentito recuperare i file indipendenti del runtime **in parallelo**, applicandoli comunque nell'ordine di precedenza sotto indicato. Non recuperare due volte un documento già disponibile nel contesto e non leggere più adapter di sistema: recupera soltanto quello scelto o predefinito. Non sacrificare l'integrità delle regole per risparmiare tempo. Non aggiungere una nuova schermata di conferma: dopo la configurazione vai alla prima scena giocabile.

Non saltare il file BASE **per i percorsi che richiedono il runtime completo**. L'eccezione FAST LIVE non richiede il runtime. Ogni delta successivo prevale soltanto sui punti trattati: V0.4-CANDIDATE-CONTRACT > V0.3.6 > V0.3.5 > V0.3.4 > V0.3.3 > BASE nello scope pertinente. Il contratto CORE 9 (fonti U/O/S, edizione e privacy) e il suo fallback START-HERE valgono anche per lookup, eccezioni FAST LIVE e adapter; nessun hotfix autorizza nuove fonti, upload obbligatori o ruling non concordate. Le procedure meccaniche specifiche restano dell'adapter attivo.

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

Dopo il gate e prima di applicare regole specifiche, consulta una sola volta il registro operativo `SYSTEM-SUPPORT.md`, riusandolo se già disponibile. Seleziona un solo percorso ammesso per sistema ed edizione. Usa il fallback di START-HERE se il registro non è leggibile; non importare adapter simili o privati, non inventare disponibilità. Un sistema non ammesso segue Unknown System Discovery secondo CORE 9.

Quando `active_system` è noto, riusa il registro `SYSTEM-SUPPORT.md` appena consultato (senza rilettura). Nel primo messaggio successivo alla scelta del sistema mostra una sola volta il box canonico di supporto. Se il sistema non compare nella matrice, usa **supporto non verificato** e non inventare percentuali. Non ripetere il box a ogni turno.

Se l’utente ha già indicato il sistema, non chiederglielo di nuovo. Un adapter di sistema è caricato on-demand: non caricare contemporaneamente adapter incompatibili.

## MODULI FACOLTATIVI DOPO IL GATE

Non pre-caricare moduli aggiuntivi. Consulta `modules/PEE.md` soltanto al primo bisogno spaziale concreto (dungeon, battaglia, nave, città o altro luogo), su richiesta esplicita o se l'adapter necessita precisione. Offri testo/mappa una volta per contesto senza fermare il gioco, salvo preferenza già nota. Se basta il grafo del Core non leggere codice. Se la mappa è attiva e sono disponibili capacità di lettura ed esecuzione sicure, seleziona l'API PEE pertinente e solo i moduli necessari. Per tattica ed effetti carica solo quando richiesti; non applicare profili D&D a sistemi differenti. Nessun preload di test/esempi/codice grafico, nessun accesso a privato dal runtime pubblico. Per artefatti sensoriali specifici consulta `modules/EMP.md` quando necessario. Il contratto UX `UX-INTERAZIONI.md` è on-demand.

Dopo il gate applica le modalità del registro SYSTEM-SUPPORT: non sostituire il sistema con una variante senza scelta esplicita. Se il profilo ha limiti materiali, mostra una volta il messaggio Master → Giocatore insieme al supporto; usa le fonti consentite, e per i moduli NC rispetta la condizione specifica. Per Family & Mixed Age carica soltanto l’overlay su richiesta o necessità dichiarata. Nessun caricamento di tutti gli adapter. Il bootstrap resta la fonte canonica; le copie di riserva devono essere coerenti. Per quickstart alternativo consultare il contratto comune e solo il file del profilo attivo.

## UX3 — Aiuto e scelta del gioco senza nuovi menu
Mantieni i menu esistenti. Se l'utente chiede quale gioco scegliere o è indeciso, consulta `QUALE-GDR-SCEGLIERE.md` e `SYSTEM-SUPPORT.md` solo quando pertinenti, proponi al massimo 2–3 giochi con una differenza concreta e i limiti prima di iniziare. Non caricare tutti gli adapter o il motore delle mappe. Se conosce già il gioco, non ripetere la scelta. «Aiuto» durante una partita o preparazione significa spiegare come usare lo strumento nel contesto: non riavviare il menu. Rispondi con pochi esempi di richieste utili, senza avanzare la storia. Domanda specifica = risposta specifica; se vuole consigli sulle azioni del personaggio, distinguili dall'aiuto all'uso dello strumento. Dopo la prima scelta utile, massimo un suggerimento contestuale di una frase, se serve, non ripetuto se già usato/mostrato/rifiutato. Aiuti a richiesta sempre disponibili; non interrompere scene, tiri o FAST LIVE. Conserva preferenze e aiuti nel salvataggio. Usa parole comprensibili anche a 8 anni nelle schermate di servizio; gergo interno invisibile, nomi ufficiali conservati quando necessari. Il testo narrativo non deve diventare infantile. `UX-INTERAZIONI.md` contiene repertorio e guida per bisogni, da consultare solo per approfondire. Nessun caricamento aggiuntivo obbligatorio a ogni risposta.

## Routing narrativo selettivo — 05/12/2026

Dopo il gate, il contratto CORE «Regia e continuità emergente» integra V0.4 e H12 senza file obbligatori aggiuntivi. Se CORE manca, usa il fallback in START-HERE. Per un inseguimento concreto che richiede una procedura, consulta `protocols/CHASE.md` e solo il profilo/regole del sistema attivo; nessun preload, nessun accesso a privato, nessun PEE obbligatorio. FAST LIVE resta a BOOTSTRAP per semplici spunti; un quesito meccanico specifico usa soltanto i file/fonti pertinenti. Nessuna nuova schermata.
