# Stile "STUDIO VERDE" — scheda definitiva (approvata dall'utente il 10 dic 2026, alla 7ª versione)

Video di riferimento approvato: `video/lezione-studio-verde/lezione-studio-verde-4k.mp4`
Prova After Effects originale dell'utente: "Composizione 1" (1920×1080, 60 fps).

## Font (l'utente ha la licenza)
- **Testo parlato:** SF Pro Display **Semibold**, bianco.
- **Parole chiave:** SF Pro Display **Black Italic**, verde neon **#00FE38**.
- Dove trovarli: pacchetto ufficiale Apple `https://devimages-cdn.apple.com/design/resources/download/SF-Pro.dmg` → estrarre con `7z x` (dmg → SFProFonts.pkg → Payload~ → Library/Fonts). **Non** sostituire con Inter.

## Testo parlato (misurato, valori a 1080p)
- Dimensione: ricavata dalla larghezza misurata: **73–80 px a 1080p** (correzione 21 dic 2026: il vecchio "≈ 60 px" era sbagliato; il motore usa 76 px). Parole chiave: ABILITÀ ≈ 162 px, super ricercata ≈ 128 px. Riga dopo riga **compatte, una sopra l'altra** (≈ 61 px tra le righe).
- Si scrive **lettera per lettera a velocità costante (~20 lettere/s)**, **non** a tempo di voce (parte anche ~0,5 s dopo la voce).
- Lettere nitide (entrata di ~0,04 s), nessuna sfocatura.
- **Bagliore esterno bianco** (profilo misurato: +83 a 1–3 px dal bordo, +55 a 3–6, +45 a 6–10, +33 a 10–15, +23 a 15–22, +14 a 22–32). Canvas: shadow bianca blur 95 alpha .8 + blur 50 alpha .25. **Nessuna ombra scura.**
- Le righe vecchie diventano **grigie** e poi si spengono; la frase nuova riparte in alto.
- Inquadratura frontale: blocco allineato a sinistra, a sinistra della testa. Inquadratura di lato: righe **centrate** che si allargano dal centro mentre si scrivono.

## Parole chiave
- Subito **sotto** le righe (stesso blocco), il testo continua sotto la parola chiave.
- Entrata: **sfocata → nitida in ~0,3 s, senza ingrandirsi**; su due righe la seconda si mette a fuoco ~0,1 s dopo.
- **Bagliore esterno verde** forte (3 strati).
- **Light sweep**: striscia bianca morbida che parte **durante** la messa a fuoco (~0,24 s dopo l'entrata), **rallenta** e si spegne **a metà parola** (~0,38 s), intensità soffusa.
- Uscita: si spegne in ~0,1 s al cambio frase / al taglio (mai sopra la faccia nell'inquadratura dopo).
- Le parole chiave che scorrono vanno **da sinistra verso destra** (regola dell'utente).

## Camera e "concatenazione dei null"
- Camera misurata dal suo render (`kit/camfit.py` → `his_cam.json`): parte da **1,31×**, **zoom lento fino a 1,59× nei primi 2,5 s** (ease-out), **panoramica** sull'inquadratura di lato, **zoom out veloce** (≈1,2× → 1,04×) sull'ultima.
- Le scritte **non stanno ferme**: il blocco scivola piano come se fosse imparentato a un null che segue la camera (a destra nella 1ª frase, a sinistra nella 2ª, verso l'alto nell'ultima: ~45–125 px/s).
- Output **60 fps** (anche se il girato è 24 fps), 4K 3840×2160.

## Zoom sulle parole importanti (nota dell'utente, 21 dic 2026)
- L'utente vuole **zoom in e zoom out sulle parole importanti (quelle colorate)**.
- Nel suo render di prova (Composizione 1) la misura dice che la camera fa **un solo movimento continuo** (1,31× → 1,59× nei primi 2,5 s, poi panoramica e zoom out finale): **nessun colpo di zoom extra** sulle parole verdi.
- Valori di riferimento misurati nei reel analizzati (`docs/analisi-stile-editor.md`): **zoom in +9% in ~0,4 s** e **zoom out −7% in ~0,25 s**, circa uno ogni 1,6 s.
- **Regola:** sui video nuovi, aggiungere un punch-in (+8/9% in ~0,35–0,4 s) quando entra una parola chiave e uno zoom out rapido (~0,25 s) per tornare, **sopra** al movimento di base della camera. Se l'utente dà un suo render con questi colpi, **misurarli** e usare i suoi valori.

## Colore delle parole evidenziate (regola dell'utente, 21 dic 2026)
- Il verde neon **#00FE38** è il colore **di default** di questo stile (in tema con lo studio verde).
- **Quando l'utente indica un colore** per le parole evidenziate (per un video o per un cliente), si usa **quel colore**: testo, bagliore esterno e light sweep si adattano al colore scelto (il bagliore usa lo stesso colore, la luce che scorre resta bianca).
- Se il colore cambia, va ricontrollata la leggibilità sullo sfondo del video.

## Audio
- **Solo audio originale**, niente effetti sonori se non richiesti, normalizzato a **−14 LUFS** (picco −1 dB).

## Metodo di lavoro (obbligatorio)
1. Se l'utente dà un suo render di riferimento: **misurarlo** (camera con `camfit.py`, scritte con `measure.py`, bagliori con `glowprof.py`) e copiare i numeri 1:1, mai a occhio.
2. Confrontare **fianco a fianco** il suo e il mio negli stessi istanti prima di consegnare.
3. Le **istruzioni esplicite dell'utente vincono** sulla copia del suo render.
4. Le scritte non coprono mai la faccia.

## Kit (in `kit/`)
- `overlay.html` — livello testi (seek(t), canvas 4K trasparente); elementi con tempi/posizioni/dimensioni misurati.
- `rend_ov.js` — renderizza i fotogrammi del livello testi (PNG trasparenti, 60 fps).
- `compose.py` — applica la camera al girato 4K, sovrappone i testi, audio normalizzato, codifica.
- `camfit.py`, `measure.py`, `glowprof.py` — misure dal render dell'utente.

## Regole del motore Jarvis prese dal render approvato (21 dic 2026, dopo le correzioni dell'utente)
- **Light sweep sempre acceso** in questo stile.
- **Lato:** 1ª inquadratura frontale → blocco **a sinistra** della testa; inquadratura di lato → righe **centrate** a destra; l'utente può imporre il lato (`--side`).
- **Blocchi:** le parole che portano alla prossima parola chiave aprono il suo blocco ("spendibile / e" sopra "super ricercata"); sotto la parola chiave resta solo la frase che chiude ("dal mercato").
- **Tenuta:** una parola chiave resta almeno 0,8 s; la riga dopo può partire **fino a 0,5 s dopo la voce** (misurato: nel render parte ~0,5 s dopo).
- **Ultima frase** ("Ogni singolo giorno"): ogni lettera **sale di ~40 px dal basso, sfocata (9 px) e trasparente, in ~0,22 s** (misurato su Composizione 1), allineata a sinistra così si scrive da sinistra a destra; **una riga grande** (~870 px di larghezza a 1080p, ~100 px), **centrata sotto la faccia**, sale di 74 px in 1 s (ease-out), iniziale maiuscola.
- **Scorrimento del blocco** verso la faccia (~45 px/s, come un null che segue la camera), le parole chiave scorrono da sinistra a destra.
- **Niente punteggiatura** nelle scritte.

## Movimento sui cambi di inquadratura (misurato sul render After Effects dell'utente, 22 dic 2026)
Richiesta dell'utente: deve esserci **sempre**, su ogni cambio di telecamera (la sua concatenazione con l'oggetto null).
- **Taglio normale (panoramica):** negli ultimi 0,38 s prima del taglio l'immagine scorre verso sinistra del 5,0% della larghezza, accelerando (curva quadratica). Dopo il taglio continua nella stessa direzione e rallenta: parte spostata del 12,5% e si ferma con costante di tempo 0,45 s (a 0,9 s ha fatto l'85%). Velocità uguale ai due lati del taglio (circa 0,27 larghezze/s).
- **Taglio verso l'inquadratura larga finale (zoom out):** negli ultimi 0,45 s prima del taglio lo zoom scende del 4,2% accelerando; dopo il taglio l'inquadratura parte 14,7% più stretta del finale e si allarga in 0,6 s (ease-out).
- Confronto misurato motore/render dell'utente: panoramica prima del taglio 4,4% contro 5,0%; dopo il taglio 8,1% contro 7,8% (da 3,9 a 4,7 s); zoom out a 5,75 s 1,106× contro 1,110×.
- **Zoom fermo attraverso il taglio** (misurato: 1,595× prima e dopo nel render dell'utente): l'inquadratura dopo il taglio parte dallo stesso zoom con cui finisce quella prima; lo zoom di una parola chiave che rientrerebbe durante il movimento sul taglio finisce prima che il movimento parta. Così cambia solo lo scorrimento e il taglio è fluido (correzione del 22 dic 2026: prima c'era un salto di zoom del 10%).
- Nel motore: `cam_curve` (quarto valore = spostamento orizzontale), tracce "movimento sul taglio" / "zoom out sul taglio" sulla timeline Camera.

## Camera misurata sul suo After Effects (23 dic 2026, export WhatsApp della lezione, fotogramma per fotogramma)
- **Una sola spinta lunga, niente colpi sulle parole chiave:** 1,322× fermo fino a 0,35 s, poi sale con curva ease-out fino a 1,607× in circa 2,95 s (0,8 s: 1,44×; 1,2 s: 1,52×; 2,0 s: 1,58×; 3,2 s: 1,61×). Sulle parole chiave lo zoom continua a crescere, non torna mai indietro.
- **Insieme allo zoom l'immagine scivola dell'11,6% della larghezza**, lontano dal lato delle scritte (scritte a sinistra → immagine verso destra). Le scritte non seguono la spinta.
- **Inquadratura dopo il taglio:** zoom fermo allo stesso valore (1,607×), c'è solo lo scorrimento del taglio.
- **Ultimo taglio:** −4% prima del taglio, poi l'inquadratura larga si apre da 1,199× a 1,052× in 0,6 s.
- **Scritte sul taglio:** il blocco non si spegne prima del taglio; resta pieno fino a +0,06 s e sparisce a +0,21 s (taglio di panoramica) o +0,13 → +0,33 s (verso l'inquadratura larga), scivolando con la stessa velocità della camera (nessun fermo).
- Confronto motore/suo: zoom entro 0,01–0,02× su tutto il clip.

## Zoom out sull'ultimo taglio (misurato sul suo After Effects, 26 dic 2026)
- Prima del taglio: lo zoom out accelera (ease-in cubico) per 0,40 s, −4,2 %, e arriva al taglio a −0,49 % a fotogramma (60 fps).
- Dopo il taglio: parte da 1,215× e continua alla stessa velocità (−0,6 % a fotogramma), picco a 0,06 s, fermo a 1,052× entro 0,6 s: s = 1,052 + 0,163·(1 + 7,81·τ)·e^(−10,5·τ).
- Prima era 1,199× con velocità tripla subito dopo il taglio: l'utente lo vedeva come un piccolo scatto. Verificato sul 4K: scarto massimo 0,004 di zoom e 0,06 % a fotogramma.
