# Registro pubblico — Ultra-Garanzia del Prezzo Negativo

**Public Stress Test V0.3 / V0.4 Candidate**  
Ultimo aggiornamento dei termini: **02/12/2026**  
Termini correnti per i nuovi test: **UGPN-PUBLIC-1.1**

**Stato della garanzia: ACTIVE — UGPN-PUBLIC-1.1.** Decorrenza: dalla pubblicazione del commit di attivazione del 02/12/2026 sul ramo main. I test precedenti conservano la versione applicabile al loro inizio. Le richieste continuano a essere verificate manualmente, anche per la versione applicabile e l'esclusione circoscritta della sezione 4-bis. Il test backend del 03/10/2026 riguardava la versione 1.0; non costituisce una nuova validazione tecnica della 1.1.

Il repository GitHub è pubblico. Non serve invito o preregistrazione per provare il Divertoscopio.

Dry-run end-to-end del 03/10/2026: **PASS** su entrambi i rami del modulo (feedback senza claim; richiesta €1 con claim creato `DA REVISIONARE` e nessun payout automatico). I dati di test sono stati poi rimossi con cleanup e il registro è tornato a 0 claim reali / capacità residua 100.

First-use Form hardening del 03/10/2026: **PASS** — help identità chiarito su nome+cognome completi; ramo Sì chiarito come riservato a 18+ e come dichiarazione di maggiore età. Backend rvalidato PASS, stato rimasto ACTIVE.

## Come funziona adesso

Con il Public Stress Test **ACTIVE**:
- chiunque può provare il Divertoscopio autonomamente;
- il feedback è facoltativo;
- non servono PRE-TEST, opt-in preventivi, Slot ID o Claim Form separati;
- chi vuole soltanto lasciare feedback sceglie **No** alla richiesta da €1 e conclude;
- chi non è soddisfatto e vuole richiedere €1 sceglie **Sì** e, nello stesso modulo, aggiunge evidenza dell’uso e metodo/dato di pagamento;
- l’Ultra-Garanzia ammette al massimo **100 claim qualificati** complessivi nella stessa fase, cumulando UGPN-PUBLIC-1.0 e 1.1;
- ogni persona fisica può ricevere al massimo **un solo payout da €1 nell’intero programma**.

## Stato economico della fase

Ultimi dati economici pubblicati: 03/10/2026. La modifica delle condizioni del 02/12/2026 non azzera né aggiorna i contatori economici; il limite resta cumulativo.

| Voce | Ultimo dato pubblicato |
|---|---:|
| Fondo nominale | €100 |
| Claim qualificati massimi — Public Stress Test | 100 |
| Claim qualificati correnti — UGPN-PUBLIC-1.0 | 0 |
| Capacità residua | 100 |
| Esposizione teorica massima Public Stress Test | €100 |
| Payout eseguiti | €0 |
| Claim qualificati non ancora pagati | €0 |
| Richieste reali UGPN-PUBLIC-1.0 ricevute | 0 |
| Stato dei termini | **ACTIVE — UGPN-PUBLIC-1.1** (02/12/2026) |

I dry-run interni e i test tecnici non vengono conteggiati come claim reali.

## Feedback senza payout

**Feedback e pagamento sono separati.** Una persona può essere critica, insoddisfatta o propositiva e scegliere comunque di non ricevere €1.

L’assenza di claim non viene interpretata automaticamente come soddisfazione.

Non esiste un cap al numero di persone che possono provare il repository o lasciare feedback; il cap riguarda soltanto i claim qualificati della fase.

## Richieste accolte

Nessuna richiesta reale accolta risultava nell'ultimo aggiornamento economico del 03/10/2026. Il cambio di versione non costituisce una nuova rilevazione delle richieste.

Quando arriveranno richieste valide, potranno essere registrate in forma anonima o pseudonima con informazioni come:

ID pubblico | data | Player/Master | versione | motivo sintetico | importo | stato pagamento | cosa è stato modificato

Non vengono pubblicati email, destinazioni di pagamento, transcript/chat, shared-link, prove private di pagamento, chiavi anti-duplicazione o dettagli tecnici antifrode.

## Cap e chiusura

La fase prevede al massimo **100 claim qualificati complessivi**, cumulando le versioni 1.0 e 1.1; nessun azzeramento del fondo, della capacità, della priorità o dei pagamenti.

Richieste duplicate, incomplete o non qualificabili non consumano capacità. Se più richieste potenzialmente qualificabili arrivano prima dell’aggiornamento che chiude il cap, la priorità segue il timestamp di invio completo del modulo.

Al raggiungimento del centesimo claim qualificato:
- lo stato viene aggiornato a **CAP REACHED / GUARANTEE CLOSED FOR NEW CLAIMS**;
- il feedback può continuare;
- nuovi claim economici non maturano sotto questa fase;
- i claim già qualificati o validamente maturati prima della chiusura restano gestiti.

## Sostenibilità e pausa diagnostica

Se emerge un abuso sistematico, una vulnerabilità tecnica, un problema normativo o un altro rischio materiale, il progetto può sospendere **nuovi claim futuri** e aprire una **PAUSA DIAGNOSTICA**.

Una sospensione futura non cancella retroattivamente un claim già qualificato o validamente maturato sotto i termini applicabili.

Per le condizioni complete vedi [ULTRA-GARANZIA.md](ULTRA-GARANZIA.md); per i test precedenti consulta [UGPN-PUBLIC-1.0](https://github.com/massimilianobanini/divertoscopio/blob/4f9ae75564abd16d68fac6b1aee4a51d5730f89a/ULTRA-GARANZIA.md). Per il trattamento dei dati vedi PRIVACY.md.
