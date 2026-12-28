# Progetto nadirdesign.ai — istruzioni permanenti

Questo file viene letto all'inizio di ogni sessione. Leggi anche i file indicati prima di lavorare.

## Stili di montaggio approvati dall'utente
- **Studio verde** (talking head, scritte SF Pro + parole chiave verde neon, zoom e scritte che si seguono): **leggi `stili/studio-verde/STILE.md` prima di montare qualsiasi video parlato.** Kit riutilizzabile in `stili/studio-verde/kit/`.
- Analisi dei reel di riferimento (formato "notizia + 3 step"): `docs/analisi-stile-editor.md`.

## Regole delle scritte per TUTTI i video (decise dall'utente, 21 dic 2026)
- **Parole importanti evidenziate:** usare sempre il **colore che indica l'utente** (se non lo dice: quello dello stile del video).
- **Light sweep** (luce bianca che scorre sulla parola): **nello stile Studio verde fa parte dello stile ed è sempre acceso** (è nel render approvato; l'utente si è lamentato quando mancava, 21 dic 2026). Negli altri stili solo **quando l'utente lo chiede**, sempre come nello Studio verde (parte durante la messa a fuoco, rallenta, si spegne a metà parola, morbido).
- **Effetto sulle scritte:** **bagliore esterno** (alone luminoso dello stesso colore della scritta), **non ombra esterna scura**. Nel render dell'utente le scritte bianche hanno il bagliore bianco e nessuna ombra.
- **Zoom:** zoom in quando entra una parola evidenziata, zoom out per tornare. **Eccezione Studio verde (misurato sul suo After Effects, 23 dic 2026):** niente colpi di zoom separati; un'unica spinta lunga e morbida (1,32× → 1,61× dalla 0,35 s in circa 3 s) che stringe mentre entrano le parole chiave, zoom fermo nell'inquadratura dopo, zoom out solo sull'ultimo taglio. Valori in `stili/studio-verde/STILE.md`.
- **Leggibilità e tempo (regola dell'utente, 21 dic 2026):** ogni scritta entra **a tempo con la voce** (sulla parola detta, ±0,05 s) e resta a schermo abbastanza per essere letta: almeno ~0,3 s per parola e mai meno di 0,8 s per blocco, salvo stile misurato diverso. Controllo obbligatorio prima della consegna.
- Valori di riferimento misurati: `stili/studio-verde/STILE.md`.

## Regole fisse dell'utente
- Copia uno stile **misurando** il render di riferimento (camera, tempi, posizioni, dimensioni, bagliori, light sweep), mai a occhio; confronta fianco a fianco prima di consegnare.
- Le istruzioni esplicite dell'utente vincono sulla copia; non fargliele ripetere.
- Scritte mai sopra la faccia. Parole chiave che scorrono: da sinistra verso destra.
- Parole chiave evidenziate: **zoom in sull'entrata e zoom out per tornare**; il **colore** è quello che indica l'utente (default dello stile se non lo dice).
- Niente musica (la aggiunge lui); effetti sonori solo se richiesti o nello stile, sempre almeno 6 dB sotto la voce; audio a −14 LUFS.
- Consegna in **4K** (niente 1080 se non richiesto); commit e push sul branch di lavoro e invio del file.
- **Colori:** ogni video si esporta in BT.709 e lo dichiara nel file (`-vf scale=out_color_matrix=bt709:out_range=tv` + `-color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709`), anche quelli fatti fuori dal motore. Senza, i colori cambiano da un lettore all'altro.
- Firma sempre **@nadirdesign.ai**. Solo affermazioni vere e verificate.
- Reel: hook dal primo fotogramma, testo nella safe zone di Instagram, tutto in Anton maiuscolo centrato per i motion design (stile reel), SF Pro per lo stile Studio verde.

## Reel senza volto / motion design (decise dall'utente, 28 dic 2026)
- **Zona Instagram, controllo obbligatorio prima di ogni consegna:** nessuna scritta fuori da x 90–990, y 270–1500 (sotto y 1050, a destra max x 930), misurata sul fotogramma finito, zoom compresi. Comando: `python3 jarvis-studio/scena/scena.py <cartella> controlla 0.1`. Il primo reel Trump/Cuba è stato bocciato per questo: 40 scritte fuori zona.
- **Font come i video di esempio, non Anton:** SF Pro Display **minuscolo e stretto**, riga piccola neutra (Medium) + **parola chiave grande e rossa (Black) attaccata sotto**, blocco unico **centrato**. Sfondi che si alternano crema e pelle nera, oggetti con ombra vera, una metafora visiva per ogni frase. Modello: `video/trump-cuba/sorgenti/` (`comune.js` = strumenti, `scene/` = una scena per file). Vince sulla vecchia regola "tutto in Anton maiuscolo" per questo stile.
- Prima di disegnare, **guardare i fotogrammi dei video di riferimento** dell'utente, non solo le analisi scritte.
- **Scena viva:** ogni motion design si costruisce una scena alla volta, dal vivo in Jarvis: `scena.py <cartella> pubblica <scena.js>` e poi `scena/base` e `live/scene` nel database. Il monitor esegue il codice vero dell'animazione, segue la scena in lavorazione, mostra le righe cambiate e segna in rosso le scritte fuori zona. `diag/scene` dice se gira nel browser dell'utente.

## Jarvis (montaggio automatico dal vivo)
- App: https://claude.ai/artifact/DUWCTa7T96bp35QYXjZSoh (sorgente `jarvis-studio/v6/jarvis.html`, database: `live/*`, `projects/*`, `commands/*`).
- Motore: `jarvis-studio/engine/` — leggi `README.md`. Quando l'utente manda un video parlato: `python3 jarvis.py run ...` in background, poi `python3 sync.py <id>` + ArtifactData batch a ogni passo, carica video e anteprime come asset, aggiorna `projects/<id>`.
- Editor (anteprima dal vivo): dopo il passo audio il motore crea `work/<id>/proxy.mp4`, `strip.jpg`, `plan.json`, `cam.json`. Caricali come asset (proxy + strip), scrivi `work/<id>/media.json` ({"proxy":url,"stripSrc":url}) e manda `live/plan` con `sync.py`: così l'utente vede il montaggio nel monitor prima che finisca il render.
- Durante il render: carica l'ultimo `work/<id>/live_*.jpg` come asset e scrivi `work/<id>/live_src.json` ({src,t}) prima di `sync.py`, così il monitor di Jarvis mostra il video che cresce. A fine lavoro cancella gli asset dei fotogrammi live.
- Modifiche dall'editor: l'app salva `edits/<id>` ({patches}) e mette in `commands` la richiesta di render. Quando l'utente scrive "esegui": leggi `commands` e `edits/<id>` con ArtifactData (out_dir), poi `python3 jarvis.py run ... --edits <file>` (stesso id, stesse opzioni) e segna il comando come fatto.
- Note al secondo dell'utente: collezione `notes` ({t, text, project, done}). Leggile quando lavori su un progetto, applicale e mettile `done: true`. Riferimento per il confronto A/B: carica la versione leggera del suo render come asset e aggiungi `ref`/`refName` in `work/<id>/media.json`.
- Taglio dall'editor: i tratti tagliati arrivano in `edits/<id>` come `patches.__cuts.cuts` ([[inizio,fine],…] in secondi del video originale); il motore li toglie dal video prima della trascrizione (`cut_source`, dissolvenze audio di 10 ms) e rimonta tutto sul video più corto. Keyframe trascinati: `inT` (entrata) e `hold` (uscita).
- Comando (Home): progetti nel database `projects/<id>` con `thumb`, `preview` (clip di 4 s caricata come asset), `kind`, `dur`; il tempo che manca arriva da `sync.py` (campi `eta`, `etaAt`, `rp` in `live/job`). I comandi dalla barra MONTA hanno anche `style`, `color`, `sweep`. Media del Comando in `jarvis-studio/v6/media/` (URL in `urls.json`).
- Lavori (Home): si aggiornano da soli da `live/job` (in corso), `commands` (da fare → fatto quando metti `status: 'fatto'`), `projects` pronti e la collezione `todo` dell'utente ({t, at, done, doneAt}). In `tasks/board` metti solo le tue voci a mano: `now` (cosa stai facendo fuori dal motore, con `p` 0–100), `todo` e `done`. Tienilo aggiornato a ogni lavoro.
- **Video fatti a mano in Jarvis:** `engine/manuale.py` (classe `Lavoro`) pubblica trascrizione, timeline, log, anteprima e avanzamento di un montaggio fuori dal motore; esempio in `video/ferrari-filo-rosso/sorgenti-voce/jarvis_live.py`. L'utente vuole vedere così ogni lavoro e vuole essere avvisato quando guardare.
- **Tempi esatti sulla voce:** per i video a mano usa l'allineamento forzato (`video/ferrari-filo-rosso/sorgenti-voce/voce/allinea.py`): faster-whisper può sbagliare di 0,2 s, la regola è ±0,05 s.
- **Effetti sonori (regola dell'utente, 28 dic 2026): da cinema, mai suoni sintetici fatti con il codice** (il motore finto è stato bocciato). Usa suoni registrati: `mcp__higgsfield__search_sound_effects` → `download_sound_effect` (Epidemic Sound; riscaricarli per ogni video, mai nel repository pubblico). Pochi suoni in gerarchia, con dinamica: onda → silenzio → colpo sulla parola chiave; il limitatore non deve schiacciarli. Devono sentirsi dal telefono (banda 300–8000 Hz) e stare almeno 6 dB sotto la voce. Esempio: `video/ferrari-filo-rosso/sorgenti-voce/sfx_cinema.py` e `mix.py`.
- **Motore sul Mac dell'utente** (installato il 27 dic 2026, Apple M4): tutto in `~/JarvisMotore` (fuori da Documenti/iCloud), si avvia con `~/JarvisMotore/monta.sh run ...` (stesse opzioni di `jarvis.py`), si aggiorna con `git -C ~/JarvisMotore/repo pull --ff-only`. Copia i video finiti in `~/Documents/Jarvis`. `confronta.py` confronta due render fotogramma per fotogramma. Lezione 02 in 4K: circa 4 min 20 s contro 11 min nel cloud. Si raggiunge solo se l'utente collega la cartella Jarvis con Remote Control.
- **App Mac (live vero):** la stessa pagina Jarvis, installata sul Mac, legge i file e avvia il motore (capability `desktop`, permesso `full-access`; codice nel blocco `MAC` di `jarvis.html`). MONTA scrive `~/JarvisMotore/lavori/<id>.json` e lancia `engine/mac/lavora.sh <id>`; `engine/mac/lavora.py` avvia `jarvis.py` staccato dall'app, scrive `live/stato.json` circa 4 volte al secondo (documenti di `sync.py`, media locali come `mac:<percorso>?<versione>`), copia il 4K in `~/Documents/Jarvis` e tiene `live/progetti.json`. Ferma = file `live/ferma`. Dopo una modifica a `engine/` serve `git pull` sul Mac. Nel browser la pagina resta com'era (comandi in coda per Claude).
- Checklist e stato: `docs/checklist-jarvis.md`. Analisi stili: `docs/analisi-*.md`.

## Approvato dall'utente il 22 dic 2026 (da tenere SEMPRE nei suoi video)
- Montaggio del motore Jarvis sulla lezione verde: **approvato**. Da mantenere in ogni video che l'utente spiega: **zoom in quando entra una parola importante e zoom out per tornare** (nello stile verde: la spinta continua misurata, vedi sopra), **light sweep** sulle parole chiave (stile verde), scritte nei lati e nei blocchi come nel suo render, ultima frase con le lettere che salgono sfocate dal basso. **Su ogni cambio di inquadratura: movimento che attraversa il taglio, e le scritte del blocco finiscono dopo il taglio scivolando con la camera** (panoramica che accelera prima e rallenta dopo, zoom out verso l'inquadratura larga), valori in `stili/studio-verde/STILE.md`.

## Approvato dall'utente il 23 dic 2026
- **Lezione 02 con la camera del suo After Effects: approvata così com'è** ("va bene così"). Lo zoom resta quello misurato (1,32× → 1,61×): **non aumentarlo** senza che lo chieda. Fluidità dei tagli = riferimento per tutti i video parlati.
- Da migliorare quando lo chiede (non ancora deciso): posizione delle scritte più naturale (stesso bordo nell'inquadratura, blocchi nella stessa zona, scostamenti misurati sul suo render).
- Prossimi lavori indicati dall'utente: sound design dai suoi video fatti a mano (li manderà), Home/Comando in stile Higgsfield ma molto più curata, poi Controlli, Progetti e Stili tutti collegati; video faceless con finto 3D (parallasse: livelli che si muovono a velocità diverse con la stessa camera).
