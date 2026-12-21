# Analisi riferimenti — lotto 2 (21 dic 2026)

5 video mandati dall'utente. Misure fatte su file (tagli, movimento per secondo, flash, loudness, transienti audio, trascrizione). I file arrivano da Pinterest/WhatsApp: risoluzione bassa, quindi i valori di colore e bagliore sono indicativi; per copiare 1:1 servono gli originali.

## Tabella misure
| # | Tipo | Formato | Durata | Taglio medio | Flash | Volume | Transienti SFX |
|---|---|---|---|---|---|---|---|
| v1 | Talking head + inserti UI (insegnante del corso, storia IG registrata col telefono) | 384×848, 60 fps | 18,1 s | — (registrazione schermo) | — | basso (registrazione) | — |
| v2 | Faceless, tipografia cinetica + oggetti 3D | 720×1280, 25 fps | 17,9 s | **0,71 s** | 9 | −14,9 dB | alto |
| v3 | Faceless, texture pelle scura, rosso/bianco | 720×1280, 30 fps | 8,6 s | **1,07 s** | 4 | — | medio |
| v4 | Infografica esplicativa | 720×1080, 30 fps | 38,7 s | lento | pochi | — | 1,2/s |
| v5 | Talking head con capitoli 1–7 | 720×1280, 23,98 fps | 60 s | 2,4 s | 14 | −17,1 dB | 1,1/s |

Audio in generale: **letto musicale sempre presente sotto la voce** (minimo circa 8–11 dB sotto la media), effetti sonori tra 0,5 e 1,2 colpi al secondo.

## v1 — insegnante del corso (lo stile delle "scritte forti")
- **Didascalie parlato:** parole singole o coppie ("fermati", "la soluzione", "un metodo", "basato"), bianche, sans pesante, **bagliore esterno bianco** marcato, nessuna ombra scura.
- **Titoli neon a due righe:** "NON È LA / RISPOSTA" = bianco con **bagliore neon rosso**, entrata con **barra rossa che fa da tendina (wipe)**; "INTELLIGENZA / ARTIFICIALE" = bianco con **bagliore blu**. Colore del bagliore = emozione della frase (rosso negativo, blu tech).
- **Inserti UI animati:** grafici Tempo di utilizzo che contano (10→17 ore, poi 14→7→2 ore) con barre viola/blu; righe di uso Premiere Pro / After Effects; saldo PayPal che conta fino a 1.450,00 € con **flash bianco** in entrata. Regola: **ogni numero detto diventa un contatore animato.**
- **Nel monitor si vede "Premiere Pro MCP … Connected / Premiere Pro Ready":** il suo editor automatico parla con Premiere tramite un server MCP. È la conferma tecnica di come collegheremo Jarvis a Premiere.

## v2 — faceless tipografia cinetica (il più veloce)
- Sfondi che **alternano crema/bianco sporco e nero**: ogni cambio di sfondo è un "reset" dell'attenzione.
- **Due livelli di testo:** parole piccole regolari + **parola chiave grande, bold, rossa** ("growth?", "still stuck", "noise", "strategy", "smart", "DM").
- **Oggetti 3D** come metafore (lampadina = idea, uomo in giacca senza volto, valigetta di soldi, tastiera, emoji 3D).
- Arco grigio enorme come linea guida, card fissata con puntina ("Value / No eyeballs / No impact / No earnings") con icone che compaiono in sequenza, logo Instagram, card profilo.
- **Un taglio ogni 0,71 s** e 9 flash in 18 s: è il ritmo massimo, adatto a hook e liste.

## v3 — faceless cinematico scuro
- Texture pelle scura, palette **solo rosso + bianco**, vignettatura radiale.
- Parola rossa che **entra sfocata e si mette a fuoco con bagliore** ("nobody"), punti di domanda solo contorno.
- Trasformazioni di forma: linea → occhio, fascio di luce rosso che proietta una banconota, **flash su bianco**, triangolo rosso come transizione, **zoom attraverso una parola**.
- Gerarchia: parola grigia piccola sopra, parola rossa grande sotto ("the more / opportunities").
- Chiusura "stop scrolling / Start Creating" con asterischi contorno che ruotano.

## v4 — infografica (cosa NON copiare)
- Sfondo scuro con pavimento a griglia rossa, titoli condensati bianchi + **corsivo scritto a mano rosso** per i commenti.
- Icone persona rosse con icone in orbita, card "Have / Don't have" con icone che saltano dentro in sequenza.
- **Ritmo lento e poco movimento**: utile solo per spiegoni lunghi. Usa foto di celebrità ritagliate: da evitare (diritti).

## v5 — talking head con capitoli
- Didascalie **bold italic pesante** di 2–3 parole; **il colore della parola chiave riprende la luce dell'inquadratura** (rosso, viola, verde acqua).
- **Card capitolo:** fondo viola, linguetta trapezio con bagliore e numero 1–7, titolo + icona lampadina.
- Overlay mirino REC con timecode, B-roll dietro di lui (immagini B/N), cornice "BEFORE", documento "VIRAL HOOKS", barra "salta annuncio" tipo YouTube, coriandoli.
- Taglio ogni 2,4 s ma **14 flash**: quando la camera è ferma, il ritmo lo tengono flash e inserti.

## Regole che ne ricavo (per il motore di Jarvis)
1. **Ritmo di base:** cambio visivo (taglio, inserto, cambio sfondo o colpo di zoom) ogni **0,7–1,1 s** nei faceless, ogni **1,5–2,5 s** nel talking head, mai un secondo fermo.
2. **Gerarchia testo a due livelli:** piccolo neutro + parola chiave grande colorata (colore scelto dall'utente).
3. **Bagliore esterno, mai ombra scura**; il colore del bagliore porta l'emozione.
4. **Ogni numero detto → contatore animato; ogni strumento nominato → la sua UI vera.**
5. **Passaggio talking head ↔ faceless:** si esce dalla faccia quando lo script entra in una lista, in un numero, in un "prima/dopo" o in un concetto astratto; si torna sulla faccia per l'opinione e la CTA. La transizione la fa un flash, un cambio sfondo pieno o uno zoom attraverso una parola.
6. **Audio:** letto musicale sotto la voce (lo aggiunge l'utente), effetto su ogni taglio/entrata (whoosh, impatto, riser, click UI), 0,5–1,2 colpi al secondo, sempre ≥ 6 dB sotto la voce.
7. **Preset da costruire:** `studio-verde` (fatto), `neon-titoli` (v1), `faceless-cinetico` (v2), `faceless-scuro` (v3), `capitoli` (v5). v4 solo come riferimento per spiegoni lunghi.
