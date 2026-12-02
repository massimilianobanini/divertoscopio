# Test di regressione V0.5.1

Dalla radice del repository, con Python 3 e, per la landing, Node.js; senza dipendenze esterne:

```sh
python tests/test_pee_regression.py
python tests/test_release.py
node tests/test_landing.js
```

Il primo script esegue 428 casi: 28 casi mirati, 100 generazioni con semi distinti e 300 scenari con due gruppi. Termina con codice non zero in caso di fallimento. Il secondo controlla registro, alias, collegamenti locali, versione, indice Brancalonia e sincronizzazione della copia operativa. Per rigenerare la copia: `python tools/build_online_start.py`.

Questi controlli deterministici non misurano il comportamento di ChatGPT, la latenza, la correttezza RAW completa o il divertimento umano. Non aumentano automaticamente le confidence pubbliche. Non eseguire Python con `-O`: gli assert della suite devono essere attivi.

Il test JavaScript esegue il codice originale di `landing.js` con un DOM e un browser simulati (20 casi). Non certifica la resa grafica o i browser reali.

La suite statica verifica anche che la schermata canonica Gioca subito sia identica nei tre contratti e che la copia operativa non si dichiari autosufficiente.
