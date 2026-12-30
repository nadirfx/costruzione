# Spot app (motion design per prodotti, 29 dic 2026) — approvato dall'utente il 29 dic 2026
Riferimento dell'utente: spot "finqube", 45 s. Modello: `video/shopify-assaggio/sorgenti/`.
- **Un solo mondo, una sola camera, nessun taglio:** ogni cosa diventa la successiva (notifiche → punti del grafico → scheda dell'app → pulsante → mappa → logo). `comune.js`: `cam(t)`, `in3d`, `apri` (un mondo si apre dentro l'altro).
- **Sfocatura di movimento vera:** più istanti dello stesso fotogramma sommati (`REGIA`), di più quando la camera corre. I numeri usano `TF`, altrimenti le cifre si sdoppiano.
- **Scritte:** SF Pro Display, riga piccola Semibold + parola chiave Heavy sotto, centrate; ogni parola sale da una maschera; parola chiave nel colore del marchio con bagliore e light sweep. Mai notifiche o schede sopra le scritte.
- **Hook:** qualcosa deve succedere entro 1 secondo (l'utente ha bocciato 2 secondi di attesa).
- **Mappe:** confini Natural Earth (pubblico dominio), camera prospettica `M3`. Google Maps no.
- **Marchi:** logo ufficiale, scritta "concept non ufficiale", dati inventati dichiarati.
- **Diretta:** una riga `// + nome` per ogni strato; `strumenti/costruisci.py` li aggiunge uno alla volta.
- **Musica (solo se la chiede):** incompetech, CC BY 4.0, citazione obbligatoria nella descrizione; l'esplosione del brano cade sul momento più forte; consegnare anche la versione con i soli effetti.

## Lezioni dopo l'approvazione (29 dic 2026)
- **La prima frase si capisce da sola:** "il tuo negozio, ore 02:14" non era chiaro all'utente; ora "sono le 2 di notte / 0 / ordini nel tuo negozio".
- **Finale:** simbolo, nome ufficiale del marchio (tracciato vero, non un font simile), poi la frase.
- **Nessun tratto vuoto:** se un'azione finisce prima della scritta, ne parte un'altra (consegne all'estero sulla mappa).
- **Il clic che cambia scena:** la camera stringe sul pulsante e la scena nuova si apre da quel punto. Le scritte vicine all'app si muovono con lei.

## Seconda versione: città 3D vera (30 dic 2026, in attesa di approvazione)
Modello: `video/google-maps-casa/sorgenti/` (`pezzi/` = percorso, Roma, Terra, schermo; `strumenti/unisci.sh` li unisce in `comune.js`).
- Dati veri da OpenStreetMap (Overpass), mai Google; three.js dentro il motore delle scene; somma di più istanti per la sfocatura di movimento.
- Un protagonista solo (il puntino blu) sempre al centro, dall'inizio fino al segnaposto.
- Hook: il mondo c'è già al primo fotogramma e crolla in mezzo secondo.
- La musica segue la storia: si spegne, torna, si ovatta (volume e filtro in `mix.py`).
- Versione 2 (richiesta «stupiscimi la cosa più forte che puoi»): hook a domanda già scritta al primo fotogramma, e l'azione cade sulla parola («e se ti perdessi **adesso?**» → la città crolla). `pezzi/2b-vita.js`: monumenti, auto e persone sulle strade vere, stormi, nuvole. Il tramonto rallenta la storia (`TAU` = tempo del film → tempo della storia) e le finestre si accendono una a una.
- Una scritta che nega quella prima («ti sei perso. no.») confonde: meglio domanda → risposta.
