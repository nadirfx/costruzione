# Checklist Jarvis — sistema di montaggio automatico

Obiettivo: l'utente manda qui un video parlato o solo la voce; Jarvis (il team di agenti) lo monta nello stile scelto, si vede lavorare dal vivo, e il risultato si apre anche in Premiere Pro.

## 1. Input accettati
- [ ] Video parlato (talking head) in 4K.
- [ ] Solo voce registrata → video faceless.
- [ ] Video di riferimento di uno stile nuovo → analisi misurata → nuovo preset.
- [ ] Materiali del cliente (logo, colori, font, B-roll) per ogni cliente in una cartella sua.

## 2. Preset di stile (ognuno con valori misurati, in `stili/<nome>/STILE.md`)
- [x] `studio-verde` — scritte SF Pro, parole chiave verdi, light sweep, camera concatenata (approvato).
- [ ] `neon-titoli` — didascalie bianche con bagliore, titoli due righe con bagliore colorato, wipe a barra, contatori UI (v1).
- [ ] `faceless-cinetico` — sfondi alternati chiaro/nero, piccolo + parola chiave grande, oggetti 3D, taglio ogni 0,7 s (v2).
- [ ] `faceless-scuro` — texture scura, rosso/bianco, blur→fuoco, zoom attraverso parola (v3).
- [ ] `titolo-elegante` — riga piccola sans + parola serif bold italic colorata con bagliore che si accende in 0,25 s (lotto 3, w1).
- [ ] `hormozi` — didascalie 2 righe bianco/rosso bold italic condensed (lotto 3, w3).
- [ ] `capitoli` — didascalie bold italic, colore dalla luce della scena, card capitolo numerate (v5).
- [ ] Regole valide per tutti: vedi `CLAUDE.md` (colore scelto dall'utente, bagliore non ombra, zoom in/out sulle parole chiave, light sweep solo su richiesta, scritte mai sulla faccia).

- Analisi complete: `docs/analisi-stile-editor.md`, `docs/analisi-riferimenti-2.md`, `docs/analisi-riferimenti-3.md`.

## 3. Team di agenti (ognuno: input → output → controllo)
| Livello | Agente | Fa | Controllo che lo rende "vero" |
|---|---|---|---|
| 1 | Direttore (Jarvis) | piano, assegna, approva | ogni passo ha un file di output |
| 2 | Regista | sceglie preset, divide lo script in sezioni, decide quando passare faceless ↔ faccia | sezioni coprono tutta la voce |
| 2 | Capo montaggio | coordina gli operativi | timeline senza buchi |
| 2 | Capo audio | coordina suono | livelli misurati |
| 2 | Controllo qualità | blocca o approva | lista controlli sez. 6 |
| 3 | Trascrittore | parole + secondi | parole sincronizzate ±0,05 s |
| 3 | Tagliatore | pause ed errori | nessuna sillaba mangiata |
| 3 | Operatore camera | zoom, punch-in, pan | nessun secondo fermo |
| 3 | Grafico | didascalie, titoli, contatori, card | safe zone, niente sulla faccia |
| 3 | Animatore faceless | scene senza volto, oggetti, transizioni | un cambio ogni 0,7–1,1 s |
| 3 | Sound designer | effetto su ogni taglio/entrata | ≥ 6 dB sotto la voce |
| 3 | Mixer | volumi, −14 LUFS | picco ≤ −1 dB |
| 3 | Analista riferimenti | misura video nuovi → preset | valori scritti nel preset |

## 4. Interfaccia Jarvis (schermate separate, non tutto insieme)
- [ ] **Team**: sfere 3D a livelli, leggibili, una etichetta per volta.
- [ ] **Log** dal vivo.
- [ ] **Editor**: anteprima grande + trascrizione con secondi + timeline a tracce (testi, clip, zoom, colore, audio).
- [ ] **Controlli** verde/rosso.
- [ ] **Clienti e progetti**.
- [ ] **Stili** (preset).
- [ ] Mockup approvati dall'utente **prima** di scrivere codice.

## 5. Collegamenti
- [x] **Chat → Jarvis dal vivo**: database dell'artifact; ogni passo che eseguo qui aggiorna la pagina.
- [ ] **Premiere Pro**: gira solo sul Mac dell'utente. Serve (a) il Mac collegato a questa sessione con Remote Control, (b) un ponte MCP/UXP per Premiere (come quello visto nel video v1), oppure in alternativa (c) export di un progetto XML/EDL che Premiere apre con tagli, zoom e grafiche come livelli separati.
- [ ] Font SF Pro installati sul Mac (licenza dell'utente).

## 6. Controlli automatici prima della consegna
- [ ] Testi sincronizzati con la voce.
- [ ] Safe zone Instagram, niente scritte sulla faccia.
- [ ] Nessun secondo fermo (misura del movimento).
- [ ] Effetti ≥ 6 dB sotto la voce, finale −14 LUFS, niente distorsione.
- [ ] Ortografia (À vere, parole giuste).
- [ ] 4K, fps corretti, peso file.
- [ ] Confronto fianco a fianco con il riferimento quando si copia uno stile.

## 7. Anti-bug
- [ ] Un video campione per ogni preset, ritestato a ogni modifica.
- [ ] Ogni errore spiegato in chiaro.
- [ ] Versioni salvate, si torna indietro.
- [ ] "Fatto" = controlli verdi + video approvato dall'utente.

## 8. Ordine di lavoro
1. Mockup schermate Jarvis → approvazione.
2. Motore con il preset `studio-verde` su un video nuovo dell'utente.
3. Preset `neon-titoli` e `faceless-cinetico`.
4. Passaggi faceless ↔ talking head nello stesso video.
5. Collegamento Premiere (Mac collegato).
6. Gestione clienti.
