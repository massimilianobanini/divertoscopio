# Audit di consolidamento narrativo e CHASE — 05/12/2026

Base pubblica: `9a3eb7c4beec781f8116e6898b2757529ffeae81`. Metodo: confronto testuale dei 13 file interessati, revisione manuale di compatibilità con contratti collegati e fonti D&D ufficiali accessibili, asserzioni deterministiche sul testo prima/dopo, dry-run di progettazione (non sessioni indipendenti). **44 asserzioni testuali** eseguite tramite JavaScript sui contenuti GitHub: base 3/44, candidato 44/44. Il numero baseline misura presenza di guardrail espliciti nuovi e preesistenti, non la percentuale di qualità o il tasso di successo del modello. Nessun actual play, CI o benchmark di latenza dichiarato come eseguito.

## Controlli riproducibili

`node tests/check-narrative-contract.mjs` dalla radice, con Node.js disponibile. Lo script verifica marker/ID, non la semantica o l'esecuzione di un LLM.

| ID | Asserzione | Base | Candidato |
|---|---|---|---|
| S01 | Core: azione già dichiarata non interrotta | GAP | PASS |
| S02 | Core: quiete, chiusura, dialogo e domanda facoltativa | GAP | PASS |
| S03 | Core: finestre reazioni/intervento prima di effetti | GAP | PASS |
| S04 | Core: assistenza preventiva | GAP | PASS |
| S05 | Core: attesa IC vs OOC | GAP | PASS |
| S06 | Core: non inventare morte/identificazione | GAP | PASS |
| S07 | Core: conseguenza locale senza thread | GAP | PASS |
| S08 | Core: ciclo e certezza separati | GAP | PASS |
| S09 | Core: scarto non cancella canon | GAP | PASS |
| S10 | Core: causalità cumulativa coincidenze | GAP | PASS |
| S11 | Core: trigger non scansione per scena | GAP | PASS |
| S12 | Core: deduplica effetti a resume | GAP | PASS |
| S13 | Core: metadati spoiler filtrati | GAP | PASS |
| S14 | Core: cambio ruolo non concede segreti | GAP | PASS |
| S15 | Core: chase con parte ferma | GAP | PASS |
| S16 | Player: salienza autonoma | GAP | PASS |
| S17 | Master: salienza autonoma | GAP | PASS |
| S18 | V0.4: salienza autonoma nel criterio originale | GAP | PASS |
| S19 | Fallback: applicazione solo se CORE manca | GAP | PASS |
| S20 | Fallback: filtro metadati e non inventare segreti | GAP | PASS |
| S21 | Fast Live: distingue OOC/IC | GAP | PASS |
| S22 | Router: niente preload | GAP | PASS |
| S23 | Chase: ammette parte inizialmente ferma | GAP | PASS |
| S24 | Chase: domanda informativa senza avanzamento | GAP | PASS |
| S25 | Chase: autorità spaziale unica | GAP | PASS |
| S26 | Chase: tracking fase/esiti pendenti | GAP | PASS |
| S27 | Chase: DICE SOURCE LOCK | GAP | PASS |
| S28 | Chase: niente azioni PG assenti | GAP | PASS |
| S29 | Chase: movimento mezzo una volta | GAP | PASS |
| S30 | Chase: conoscenza per osservatore | GAP | PASS |
| S31 | Chase: fine individuale non globale | GAP | PASS |
| S32 | Chase: pareggio senza complicazioni arbitrarie | GAP | PASS |
| S33 | Chase: OOC non turno | GAP | PASS |
| S34 | 2014: conteggio Scatti e fonte | GAP | PASS |
| S35 | 2024: totale iniziale, quote ancora presenti | GAP | PASS |
| S36 | 2024: recupero senza doppia sottrazione | GAP | PASS |
| S37 | 2024: nessun reset a metà | GAP | PASS |
| S38 | Chase: fallback non RAW | PASS | PASS |
| S39 | Chase: non riproduce tabelle proprietarie | PASS | PASS |
| S40 | Edizioni separate, errata ufficiale | PASS | PASS |
| S41 | Nessun nuovo menu o lettura pre-gate | GAP | PASS |
| S42 | Regressione: tutti 44 ID univoci | GAP | PASS |
| S43 | Test indipendenti dichiarati aperti | GAP | PASS |
| S44 | No claim di memoria segreta | GAP | PASS |

## Dry-run di progettazione

I seguenti casi sono esaminati come scenari ipotetici, non transcript di chat indipendenti. L'esito atteso è un oracolo per i prossimi test, non una misura dell'AI. I 29 casi originali restano aperti in actual play, e 15 casi limite sono aggiunti alla suite (totale 44).

| Casi | Input sintetico | Comportamento atteso dopo consolidamento | Guardrail |
|---|---|---|---|
| N01–N02,N23 | Incidente: una donna cade; i PG fuggono, nessun testimone. | Non stabilire morte né identità dei colpevoli dal solo evento. Se in seguito morte accertata e pista plausibile, familiari con intenzioni distinte, anche giustizia/risarcimento. Nessun esito obbligato. | Causa/effetti confermati, CANDIDATE/CANON. |
| N03,N07–N08,N27 | Pensionato: tre ritorni possibili, il quarto richiederebbe un viaggio improbabile; tono serio. | Non farlo ricomparire arbitrariamente. In tono comico può adattarsi o cambiare attività, poi dormienza; in tono serio nessuna gag automatica. | Plausibilità cumulativa, H12, tone. |
| N04–N06,N17 | Mercante aiutato; PNG della trama muore; i PG rifiutano il gancio. | Possibile alleanza se coerente, non premio garantito; perdita valida cambia piano; nessun gancio riciclato. | Agency e source fidelity. |
| N09–N12,N21,N28 | Piazza, passante urta PG, oppure ascensore disponibile; PG dichiara già di entrare. | Dettaglio giocabile se necessario; risolvi intento già espresso; se effetto materiale, finestra di reazione/tiro secondo regola prima dell'esito. No tiro inventato. | Scene handoff non interrompe. |
| N13–N16,N22,N26 | Principiante teme risposta errata; esperto rifiuta aiuto; PG aspetta 10 minuti; domanda OOC. | Chiarire possibilità e pochi esempi per il primo; nessun menu per esperto; attesa IC avanza tempo, OOC no. | Assistenza adattiva e PC_KNOWN. |
| N18–N20,N24–N25 | 100 PNG, checkpoint senza segreti, recap ripetuto e host cambia ruolo. | Archivia non rilevanti; non cancellare canon; nessun effetto duplicato, ID/trigger spoiler filtrati; nessuna ricostruzione dei segreti. | Persistenza limitata a stato disponibile. |
| C01–C02,C07,C12,C16 | 2014/2024; 2024 totale 5 di cui 2 preesistenti e 3 chase; solo SRD o DMG adottato. | Se DMG 2024 attivo, uscita al totale 5; breve riposo completato rimuove 3 chase ancora presenti, restano 2 preesistenti salvo altra regola. Solo SRD: nessun recupero speciale automatico. Fonte non disponibile: ruling dichiarato. | Errata 2025, no doppio recupero, edizioni separate. |
| C03–C06,C09–C10,C13–C15 | Più attori, mezzo con passeggeri, uno attende per intercettare, qualcuno si ritira, il bersaglio sparisce dietro una curva. | Un movimento mezzo, coordinate/grafo coerenti, tiri secondo consenso; fine individuale distinta, nessuna cattura per sola vicinanza, perdita vista non fuga automatica. Se transizione, preserva risorse/turno. | Chase state e routing. |
| C08,C11 | Avvio normale, FAST LIVE narrativo, domanda sulle regole fuori gioco. | Zero letture specialistiche richieste all'avvio o per spunto; domanda specifica consente lettura CHASE senza avviare scena. | Routing post-gate. |

## Fonti e limiti

- Indici ufficiali: https://www.dndbeyond.com/sources/dnd/dmg-2014 e https://www.dndbeyond.com/sources/dnd/dmg-2024 .
- Errata 30/04/2025: https://www.dndbeyond.com/sources/dnd/sae/dungeon-masters-guide . Conferma uscita a 5 livelli totali di Exhaustion e recupero dei livelli acquisiti durante l'inseguimento. Il manuale completo non è stato verificato integralmente; ordine e casi non chiariti richiedono fonte autorizzata/ruling. Nessuna tabella proprietaria copiata.
- Il protocollo è conversazionale, non un motore deterministico di regole. Persistenza segreta tra chat resta condizionata alla disponibilità reale di uno stato autorizzato. Non attribuire a questi controlli una misura FUN, Desire to Return o latenza.

## Footprint

Caratteri dei file operativi modificati (esclusi documentazione e test): base 296598, candidato 296672. Misura testuale, non token o latenza. Nessun nuovo modulo obbligatorio al gate; CHASE resta on-demand, script di test mai caricato durante PLAY.
