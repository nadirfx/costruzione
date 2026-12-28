# Studio blu (parlato + animazioni 3D dietro la persona)
Primo video: `video/awareness-blu/` (28 dic 2026). Stesse regole dello Studio verde per scritte, tempi e light sweep; qui cambia il colore e si aggiungono le scene animate.

## Scelte dell'utente
- Parole chiave **blu `#2BA6FF`**, SF Pro Black Italic, bagliore a 3 strati, light sweep. Riga bianca SF Pro Semibold sopra.
- **All'inizio resta lo sfondo vero della persona**: niente cerchi, alone o polvere intorno. Gli effetti entrano solo quando la frase li chiama (thoughts, world, proactive) e poi **si torna al suo sfondo**.
- Le parole che contano sono tutte colorate, anche quella dopo una parola sbarrata (`awareness` a 12,2 s).
- Niente lag, mai: vedi sotto.

## Scene
1. Hook pulito, spinta di camera 1,02 → 1,15×. 2. Tuffo nell'orologio. 3. Il quadrante diventa la settimana che si riempie. 4. Apertura a iride, rete di pensieri dietro e davanti alla testa. 5. Volo dentro la rete, persone collegate. 6. Frustata di camera, il mondo sorge dietro di lui. 7. Parola sbarrata in blu. 8. Silenzio, poi boom su "proactive".

## Lezioni tecniche (valgono per tutti i video parlati)
- **Controllare sempre i fotogrammi doppi della clip**: un video a 25 fps salvato a 30 ha 1 fotogramma su 6 ripetuto e lagga. `strumenti/fluido60.py` toglie i doppi e ricostruisce i 60 fps veri (flusso ottico nei due sensi). Le posizioni dei doppi cambiano a ogni taglio nascosto: misurarle, non darle per regolari.
- I tagli nascosti della clip vanno messi sotto un cambio scena.
- Nei movimenti veloci i bordi si allungano (`striscia:1`), non si specchiano: una faccia specchiata si nota.
- 4K da una clip piccola: `strumenti/ingrandisci.py` (volto con AI, 70% + 30% originale per tenere la pelle naturale).
- Suoni: bassi da trailer con corpo tra 350 e 5500 Hz, altrimenti dal telefono non si sentono.
