# Divertoscopio — Runtime Hotfix Router V0.3

Questo file mantiene compatibilità con `START-HERE.md`, che nel Public Stress Test V0.3 punta a `RUNTIME-HOTFIX-V0.3.2.md`.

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

**VELOCITÀ POST-CONFIGURAZIONE:** solo dopo la risposta alle impostazioni, se gli strumenti permettono letture multiple nella stessa chiamata, è consentito recuperare i file indipendenti del runtime **in parallelo**, applicandoli comunque nell'ordine di precedenza sotto indicato. Non recuperare due volte un documento già disponibile nel contesto e non leggere più adapter di sistema: recupera soltanto quello scelto o predefinito. Non sacrificare l'integrità delle regole per risparmiare tempo. Non aggiungere una nuova schermata di conferma: dopo la configurazione vai alla prima scena giocabile.

Non saltare il file BASE **per i percorsi che richiedono il runtime completo**. L'eccezione FAST LIVE sopra non richiede il runtime. In caso di conflitto, ogni delta successivo prevale soltanto sui punti che tratta esplicitamente: V0.4-CANDIDATE-CONTRACT > V0.3.6 > V0.3.5 > V0.3.4 > V0.3.3 > BASE nello scope pertinente.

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

Dopo aver caricato i file runtime disponibili e prima di applicare regole specifiche:

- se il sistema attivo è **D&D 5e 2014 / SRD 5.1**, usa `adapters/5e-srd51/ADAPTER.md`;
- se il sistema attivo è **D&D 2024 / regole revisionate 2024 / 5.5e / SRD 5.2.1**, usa `adapters/5e-srd521/ADAPTER.md`;
- se il sistema attivo è **Daggerheart™ (adapter sperimentale non ufficiale, SRD 2.0)**, usa `adapters/dh-srd20/ADAPTER.md`;
- se non esiste un adapter pubblico per sistema/versione, usa il percorso Unknown System Discovery di `START-HERE.md` e non importare un adapter “simile”.

Dopo che `active_system` è noto, consulta `SYSTEM-SUPPORT.md`. Nel primo messaggio successivo alla scelta del sistema mostra una sola volta il box canonico di supporto. Se il sistema non compare nella matrice, usa **non valutata** e non inventare percentuali. Non ripetere il box a ogni turno.

Se l’utente ha già indicato il sistema, non chiederglielo di nuovo. Un adapter di sistema è caricato on-demand: non caricare contemporaneamente adapter incompatibili.
