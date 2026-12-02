# PUBLIC STRESS TEST V0.3 — FEEDBACK & METRICS

## Scopo

Misurare se il Divertoscopio produce realmente **divertimento**, **voglia volontaria di tornare** e un’esperienza utile con attrito ragionevole. Il feedback deve generare decisioni di miglioramento, non diventare un questionario infinito.

## Principio operativo corrente

**ASK ONLY WHAT CANNOT BE OBSERVED.**

Per i nuovi test del Public Stress Test V0.3 / V0.4 Candidate / **UGPN-PUBLIC-1.1**, chi vuole lasciare feedback usa **un solo modulo user-facing**. Non duplicare prima in chat FUN, Desire to Return, Best Thing o Main Change.

Non servono invito, preregistrazione, PRE-TEST, Slot ID o Pilot ID.

Campi visibili a tutti:

- nome e cognome; il help text deve chiedere **nome e cognome completi** e scoraggiare nickname, perché il limite economico è per persona fisica;
1. **FUN** — Quanto ti sei divertito? 0–10;
2. **DESIRE TO RETURN** — Quanto vorresti tornare a giocare un'altra sessione perché questa esperienza ti è piaciuta? 0–10;
3. cosa migliore — facoltativo;
4. cosa principale da cambiare — facoltativo;
5. dopo averlo usato davvero, non sei soddisfatto e vuoi richiedere €1 con l’Ultra-Garanzia? — No / Sì. Nel help text del ramo economico deve essere esplicito che **Sì è riservato a 18+ e selezionarlo equivale a dichiarare di avere almeno 18 anni**.

Se **NO**: submit e fine.

Se **SÌ**, nello stesso modulo:
6. chat usata / prova equivalente;
7. metodo + dato necessario al pagamento.

Vicino al campo 6 il modulo deve contenere istruzioni semplici per **condividere il link della chat ChatGPT usata** e un richiamo a controllare che non contenga dati personali/sensibili non necessari.

Non inserire queste istruzioni nel normale onboarding del repository: servono soltanto a chi arriva volontariamente al modulo. Se una persona interrompe esplicitamente perché l'esperienza non funziona, è frustrante o non le piace, il Form può essere offerto una sola volta anche prima di una normale chiusura; una pausa neutra non è un failure.

## North Star

### 1. FUN
Quanto ti sei divertito? 0–10.

### 2. DESIRE TO RETURN
Quanto vorresti tornare a giocare un'altra sessione perché questa esperienza ti è piaciuta? 0–10.

Non usare Desire to Return per massimizzare durata compulsiva, cliffhanger artificiali o difficoltà a smettere.

## Dati qualitativi minimi

- **Best Thing** — cosa ha funzionato meglio;
- **Main Change** — la principale cosa da cambiare.

Questi campi possono essere facoltativi: un punteggio autentico vale più di un modulo abbandonato.

## Metriche diagnostiche — osservare quando possibile

Non trasformare automaticamente queste metriche in altre domande obbligatorie. Quando esiste un transcript o una sessione osservabile, ricavare direttamente:
- libertà di scelta / agency;
- pacing e turn latency;
- Time to First Play;
- rules corrections/errori;
- contraddizioni di stato/memoria;
- spoiler / knowledge leak;
- player-action takeover;
- hidden railroading;
- dice integrity / hidden fudging;
- source fidelity;
- continuity / resume accuracy;
- correction burden;
- media/tool latency;
- closure della sessione;
- uso effettivo di prep/materiale per i Master.

**UNKNOWN è un valore valido.**

## Context fields

Raccogliere automaticamente quando conoscibili senza attrito:
- framework/product version;
- data;
- ruolo = PLAYER / MASTER / BOTH;
- sistema / edition;
- modalità di gioco;
- solo / gruppo;
- AI platform/model se realmente esposto o dichiarato;
- response mode se conoscibile;
- protocollo/adapter usato;
- adventure type = published / original / hybrid;
- interaction/media mode = TEXT_FIRST / immagini on request / altro quando pertinente.

Non inventare dati mancanti.

## Master metrics

Quando il test riguarda un Master umano, osservare o raccogliere solo se realmente utile:
- PREP TIME ACTUAL;
- PREP TIME COUNTERFACTUAL;
- PREP USED / curation ratio;
- GM friction/stress;
- quale supporto ha fatto risparmiare lavoro;
- quale supporto ha creato lavoro inutile;
- **MASTER ROLE-ENTRY ENABLEMENT**.

Non creare un secondo questionario Master obbligatorio.

## Provenienza dell’evidenza

Ogni conclusione dovrebbe distinguere:
- **DECLARED**;
- **OBSERVED**;
- **INFERRED**;
- **CONFIDENCE**.

Una persona può dichiarare di essersi divertita molto e, contemporaneamente, avere dovuto correggere spesso l’AI.

**EXPERT RESCUE ≠ BASELINE PASS.**

## Correction burden

Quando la chat è disponibile, contare o stimare separatamente:
- correzioni di regole;
- correzioni di stato/canon;
- reminder di istruzioni già date;
- richieste di tiro/meccanica che l’AI avrebbe dovuto attivare;
- ripristini di agency;
- reindirizzamenti verso la fonte/modulo;
- altri interventi in cui il giocatore diventa di fatto hidden GM/debugger.

## Ultra-Garanzia — UGPN-PUBLIC-1.1

Feedback e richiesta economica sono metriche diverse.

Campi interni utili:
- claim_requested = YES / NO;
- evidence_verified = YES / NO / PARTIAL;
- lifetime_payout_check;
- claim_qualified;
- versione delle condizioni applicabile al test; per i test iniziati sotto UGPN-PUBLIC-1.1, verifica umana della sezione 4-bis quando pertinente. Nessuna esclusione retroattiva, nessuna decisione automatica; cap unico cumulativo fra le due versioni;
- qualified_claim_cap_position;
- payout_status;
- correction_burden quando il transcript lo consente.

Interpretazione:
- feedback negativo senza claim ≠ soddisfazione;
- claim richiesto ≠ claim automaticamente qualificato;
- claim qualificato ≠ payout automatico;
- un dry-run interno ≠ claim reale;
- transcript/evidenza richiesta soltanto nel ramo €1 o condivisa volontariamente per ricerca.

Per UGPN-PUBLIC-1.1 (dal commit di attivazione del 02/12/2026; i test precedenti conservano i termini originari):
- non serve appartenenza a una lista di invitati;
- il feedback resta aperto;
- l’Ultra-Garanzia ammette massimo **100 claim qualificati**;
- richieste duplicate/incomplete/non qualificate non consumano capacità;
- la priorità in caso di sovrapposizione al cap segue il timestamp di invio completo del modulo.

## Iteration loop

SESSION/USE → FEEDBACK → FAILURE/SUCCESS CLASSIFICATION → aggiornamento del modello Player/GM → 1–3 cambiamenti ad alto ROI → nuovo test

## Failure examples

Fra i failure da classificare quando osservati:
- onboarding troppo lungo;
- wrong experience match;
- player-action takeover;
- hidden railroad;
- state/memory failure;
- rules error;
- spoiler/knowledge leak;
- pacing drag;
- too much explanation;
- too little support;
- combat static/low-decision;
- investigation block;
- NPC flat/incoherent;
- consequence arbitrary;
- plot armor/fudging;
- over-prep;
- missing critical asset;
- tool/UX friction;
- safety/expectation mismatch;
- repetitive loop / no state change;
- no natural session closure.

## Success examples

- high agency;
- strong tension;
- fast Time to First Play;
- memorable NPC;
- satisfying consequence;
- meaningful tactical decision;
- strong discovery;
- surprise without cheating;
- high immersion;
- low-prep/high-value;
- Desire to Return;
- satisfying closure.

## Versioning

Versione prodotto corrente: **Public Stress Test V0.3**.  
Runtime del Public Stress Test corrente: **baseline V0.3.2 + delta V0.3.3–V0.3.6 + RUNTIME-V0.4-CANDIDATE + V0.4-CANDIDATE**. **IMPLEMENTED ≠ VALIDATED. Il questionario pubblico resta unico.**  
Termini correnti per i nuovi test: **UGPN-PUBLIC-1.1**.

I test iniziati sotto termini precedenti restano attribuiti alla versione allora applicabile.

## Guardrail finale

Ridurre la frizione del feedback è un successo soltanto se non rende impossibile capire il risultato.

Per il Public Stress Test corrente la priorità è:

**poche domande soggettive ad alto valore + osservazione tecnica dal transcript quando disponibile.**
