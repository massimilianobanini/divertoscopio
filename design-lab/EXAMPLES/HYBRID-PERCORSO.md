# Il sentiero dei fari — micro-prototipo ibrido originale
Prova dimostrativa isolata, non regolamento di un gioco commerciale. Scegli o approva l'esempio prima di usarlo. Un esploratore deve raggiungere il faro e trasmettere un segnale, recuperando un codice lungo il percorso. Una pedina, sei caselle (0–5), cinque turni al massimo, energia iniziale 5, codice e segnale inizialmente assenti. Tutti i dati della prova sono pubblici. Nessun tiro, nessun asset obbligatorio.

```
0 Partenza — 1 Bosco — 2 Torre — 3 Belvedere — 4 Costa — 5 Faro
```

Ogni turno ha due fasi: viaggio e scena. In viaggio puoi camminare di una casella (1 energia) o accelerare di due (2 energia), senza superare 5 né spendere energia non disponibile. Dopo il movimento, descrivi soltanto ciò che l'esploratore può percepire; nessun esito aggiuntivo inventato. Nelle caselle 1–4 scegli una sola azione di scena: riposare (+2 energia fino a 5), osservare (nessuna modifica), oppure recuperare il codice nelle caselle 2 o 3 (1 energia, solo se ancora assente). Al faro puoi trasmettere (solo se hai il codice) oppure rinunciare. Concludere la scena avanza di un turno. Vinci con il segnale trasmesso; altrimenti perdi se rinunci, completi cinque turni o sei a zero energia all'inizio del viaggio. La vittoria ha precedenza. Non puoi agire dopo la fine.

La variante da tavolo usa gli stessi stati e azioni, senza descrizione narrativa; quella ibrida collega la scelta alla scena e alle conseguenze senza consumare risorse una seconda volta. Non sono stati verificati eventuali vantaggi di divertimento o immersione. Il ponte narrativo non autorizza automaticamente ulteriori azioni meccaniche: ogni cambiamento richiede approvazione e una nuova prova.

Per la prova numerica facoltativa, `HYBRID-PERCORSO.json` è un progetto dimostrativo completo con la formalizzazione già installata e regole congelabili. Non sovrascrivere il progetto dell'autore; usa una copia isolata o il percorso testuale. `HYBRID-PLAN.json` è il piano dichiarativo separato. Rule Engine esegue le azioni; Project IO salva e ripristina. Non serve un secondo stato. La validazione tecnica non attesta qualità narrativa né bilanciamento.
