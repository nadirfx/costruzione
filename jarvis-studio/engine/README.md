# Motore di montaggio Jarvis

Monta da solo un video parlato con gli stili misurati dai riferimenti dell'utente e aggiorna Jarvis dal vivo.

## Uso
```bash
python3 jarvis.py run --video IN.mp4 --project lezione-03 --name "Lezione 03" \
  --style studio-verde --keywords "abilità,super ricercata,opportunità" [--color #00FE38] [--sweep] [--preview]
```
- `--style`: `studio-verde` (approvato), `titolo-elegante`, `hormozi`, `neon-titoli`.
- `--color`: colore delle parole chiave (se non lo dai: quello dello stile).
- `--sweep`: light sweep sulle parole chiave (solo quando l'utente lo chiede).
- `--preview`: anteprima veloce 1920 px / 30 fps. Senza: risoluzione piena (4K) a 60 fps.
- `--fix "abilita=abilità"`: corregge l'ortografia della trascrizione.
- `--side "sinistra,destra,auto"`: lato delle scritte per ogni inquadratura (vince sul lato scelto dal motore). Studio verde di default: 1ª inquadratura a sinistra, come nel render approvato.

## I 10 passi (ogni passo = un agente di Jarvis)
1. Ricevo il video (JARVIS) · 2. Trascrizione parola per parola (Trascrittore, faster-whisper)
3. Inquadrature e volto (Operatore camera: tagli + volto per inquadratura)
4. Regia e parole chiave (Regista) · 5. Scritte (Grafico) · 6. Camera e zoom (Operatore camera)
7. Audio −14 LUFS (Mixer) · 8. Render (Grafico + Capo montaggio) · 9. Controlli · 10. Esportazione

Prima del render, se una scritta finisce sulla faccia, il controllo la boccia e il Grafico la sposta dall'altra parte (fino a 3 tentativi).

## Controlli (misure vere sul file finito)
Sincronizzazione con la voce (±0,05 s) · tempo di lettura · scritte fuori dalla faccia · safe zone · **fluidità dei tagli** (velocità di zoom e panoramica uguale ai due lati di ogni taglio: scarto ≤ 40 %, minimo 0,15 % a fotogramma a 60 fps; il suo AE passa con −0,49 → −0,60) · secondi fermi · volume −14 LUFS e picco · effetti sotto la voce · **colori** (BT.709 scritto e dichiarato nel file: senza, il verde #00FE38 su alcuni lettori esce 218 invece di 254) · formato.
Esito: OK, Avviso (si consegna, da guardare) o Bocciato (non si consegna).

## Dal vivo
- Ogni passo scrive `jarvis-studio/projects/<id>/state.json` ed `events.jsonl`.
- `python3 sync.py <id>` trasforma lo stato nei documenti che Jarvis legge (`live/*`, `projects/<id>`); Claude li invia al database di Jarvis mentre il motore lavora.
- Jarvis: https://claude.ai/artifact/DUWCTa7T96bp35QYXjZSoh

## Font
I font Apple (SF Pro, New York) non stanno nel repo: elenco in `fonts.txt`, si estraggono dai pacchetti ufficiali Apple in `engine/fonts/`. Se manca un font il motore si ferma e lo dice.

## Cosa non fa ancora
- Stili faceless (cinetico, scuro), capitoli e notizia + 3 step: analizzati, non ancora nel motore.
- Taglio automatico delle pause (le pause restano come registrate).
- Effetti sonori e B-roll.
- Collegamento a Premiere Pro (serve il Mac collegato).
