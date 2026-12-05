# Budget GitHub e standard degli asset — RC08

Decisione 4 dicembre 2026. Non massimizzare i byte: massimizzare funzionalità, qualità e affidabilità per byte, lasciando capacità di crescita. Il budget è un vincolo ingegneristico interno, non una dichiarazione che GitHub garantisca servizio sotto ogni soglia. Rivedere le fonti prima di ogni release pubblica.

## Limiti ufficiali rilevanti

- Git: oltre 50 MiB avviso, oltre 100 MiB blocco; upload da browser al massimo 25 MiB. Obiettivo raccomandato per oggetto: 1 MB. Push singolo massimo 2 GiB.
- Repository: dimensione compressa `.git` raccomandata non oltre 10 GB, ma mantenere idealmente meno di 1 GB secondo la guida ai file pesanti; directory 3.000 elementi, profondità 50, 5.000 branch (raccomandazioni). Non confondere working tree, oggetti storici e Pages.
- Pages: sorgente raccomandato entro 1 GB, sito pubblicato non oltre 1 GB; 100 GB/mese di banda e 10 build/ora sono soglie flessibili (la seconda non si applica al workflow custom); deployment timeout 10 minuti. Pages è statico, non un backend persistente. Le condizioni d'uso escludono l'hosting di SaaS commerciale come finalità primaria e transazioni sensibili.
- API: Contents al massimo 1.000 voci per directory, richieste standard fino a 1 MB per la lettura del contenuto; oltre 1 MB fino a 100 MB usare media type supportati. Trees ricorsivo soggetto a troncamento: verificare `truncated`, recuperare sottostrutture se necessario. Rate limit dipendente dall'autenticazione; 60 richieste/ora non autenticate e di norma 5.000/ora autenticate; rispettare header, quote secondarie e backoff. Non interrogare API a ogni turno; utilizzare commit fissato e cache.
- Diff UI: 300 file, 20.000 righe/1 MB raw complessivi, 500 KB raw per file; non è il limite del numero di file di un commit. Revisionare offline il diff completo, anche se la UI tronca.
- Releases: massimo 1.000 asset, ciascuno inferiore a 2 GiB; nessun tetto totale o banda documentato nella guida, sempre soggetto alle condizioni d'uso. Non usarle come espediente per aggirare Pages.
- Git LFS: Free/Pro 2 GB/file; quote Free 10 GiB storage e 10 GiB banda inclusi, costi e blocchi oltre quota. Pages non supporta LFS direttamente. Nessuna dipendenza LFS obbligatoria. Actions: runner standard per repo pubblici gratuiti secondo guida, cache e artifact hanno regole/quota separate; Free 500 MB artifact, 10 GB cache per repository. Non caricare archivi privati o build ripetitive nella cronologia.

Fonti ufficiali verificate 2026-12-04:
https://docs.github.com/en/repositories/creating-and-managing-repositories/repository-limits
https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-large-files-on-github
https://docs.github.com/en/get-started/using-git/troubleshooting-the-2-gb-push-limit
https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
https://docs.github.com/en/rest/repos/contents
https://docs.github.com/en/rest/git/trees
https://docs.github.com/en/rest/using-the-rest-api/rate-limits-for-the-rest-api
https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases
https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage
https://docs.github.com/en/billing/concepts/product-billing/git-lfs
https://docs.github.com/en/actions/reference/limits
https://docs.github.com/en/billing/concepts/product-billing/github-actions

## Gate interni (avviso / blocco)

Valori esatti in `budget.json`. Albero complessivo 250/500 MB; grafica 150/300 MB, resto 100/200 MB. Pages generato 100/300 MB, file 1 MB/8 MiB, directory 200/500 elementi, profondità 12/20. Delta non compresso 20/100 MB; percorsi cambiati 200/500. Cronologia Git reale 500 MB/1 GB; banda Pages 50/70 GB mensili, deployment 240/480 s; dati iniziali obbligatori della grafica 1/3 MB. Questi tetti conservativi non sono obiettivi da riempire. Le quote secondarie e i limiti di servizio si controllano comunque prima della pubblicazione. Il delta non compresso non è la dimensione del pack Git: verificare la dimensione reale del push se grande. Il limite Pages va controllato sul prodotto pubblicato, non sullo ZIP privato o sulla sola cartella del modulo.

Eseguire dal checkout: `python modules/graphics3d/governance/budget_check.py --repo . --ref HEAD --base-ref <commit-base> --pages-dir <build-directory>`. Per candidati privati usare `--overlay-graphics <cartella-modulo>` per simulare l'integrazione nel tree pubblico. Il gate restituisce 2 su STOP; `--require-all` blocca anche i valori non misurati. Misurare separatamente cronologia, traffico, tempi deployment e byte trasferiti iniziali, passarli con le opzioni CLI. Una verifica parziale non significa approvazione di release. Budget a rischio: fermare espansione, deduplicare, compattare, ridurre LOD e asset superflui, poi ripetere test. Nessun force push per recuperare spazio senza autorizzazione esplicita.

## Standard creativo e prestazionale

- Miniature direttamente sul terreno, nessuna basetta geometrica: PG, PNG, animali e mostri. Indicatori opzionali solo UI. Se identità/aspetto non autorizzato, segnalino neutro, non inventare creatura o equipaggiamento. Cadavere distinto da creatura attiva.
- Creare originali con primitive condivise, componenti semantici, materiali, orientamento, pose e varianti. Niente importazione di terze parti obbligatoria, niente loghi o asset derivati da IP protette. Proposta licenza MIT per generatori coerentemente con repository; per eventuali file artistici autonomi, CC0 dedicata da approvare esplicitamente prima della release, con manifest di provenienza. Non si può garantire protezione autorale o assenza di ogni rivendicazione solo perché l'asset è originale. I modelli attuali sono generati da codice, non file GLB.
- Caricare il renderer solo con opt-in; cataloghi tematici in indici piccoli, nessun accesso dell'AI ai binari, nessun catalogo intero a ogni turno. Comprimere texture/preview, condividere materiali e mesh, usare LOD, culling, caching, disporre gli oggetti non più necessari, limitare memoria. Costruire e aggiornare su ID e revisioni, autorità PEE/Master, mai dati segreti nel client. Nessun budget grafico giustifica tagliare controlli narrativi o di sicurezza.
- Misurare separatamente rete fredda/calda, tempo primo gioco testuale, latenza Master/PEE, frame time, memoria, errori, byte scaricati e traffico mensile. Non promettere FPS non testati. Non pubblicare demo autonome duplicate, ZIP storici, screenshot di test, cache, dati privati o sorgenti upstream copiati. Conservare evidenze private su Drive. GitHub Pages serve il frontend statico, non sessioni private o chiavi API. Costi e autorizzazioni per eventuale backend ChatGPT separati.
