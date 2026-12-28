# Checklist Jarvis — sistema di montaggio automatico (versione completa)

**Obiettivo:** l'utente scrive un comando in chat e manda un video parlato o solo la voce. Jarvis (il team di agenti) lo monta nello stile scelto; l'utente vede il lavoro dal vivo nell'app e il risultato si apre in Premiere Pro con livelli modificabili.

**Regola d'oro:** niente è "fatto" finché non è **misurato** e **approvato dall'utente**. Ogni voce sotto ha un modo per verificarla.

Mockup approvati da usare come base: https://claude.ai/artifact/XPRFRxtzmzqqLu45FEXJ6j (Team, Editor, Controlli, Clienti, Stili).

---

## 0. Regole fisse (valgono per tutto, da `CLAUDE.md`)
- [ ] Copiare uno stile **misurando** il render di riferimento (camera, tempi, posizioni, dimensioni, bagliori, light sweep), mai a occhio; confronto fianco a fianco prima di consegnare.
- [ ] Istruzioni esplicite dell'utente > copia del riferimento. Mai fargliele ripetere: ogni nuova regola va scritta in `CLAUDE.md` o nello `STILE.md` dello stile.
- [ ] Scritte **a tempo con la voce** (±0,05 s) e leggibili (≥ 0,3 s a parola, ≥ 0,8 s a blocco).
- [ ] Scritte **mai sulla faccia**; dentro la safe zone di Instagram.
- [ ] Parole chiave: **colore scelto dall'utente**, **zoom in all'entrata + zoom out per tornare**, **bagliore esterno** (non ombra scura).
- [ ] Light sweep **solo su richiesta**.
- [ ] Parole chiave che scorrono: **da sinistra a destra**.
- [ ] Niente musica (la mette l'utente); effetti ≥ 6 dB sotto la voce; finale −14 LUFS, picco ≤ −1 dB.
- [ ] Consegna **4K**; commit e push; firma @nadirdesign.ai; solo affermazioni vere.

## 1. Font e tipografia
- [ ] **SF Pro Display** come font dell'interfaccia (su Mac/iPhone è già nel sistema: `-apple-system`), fallback Inter Tight.
- [ ] Per i video: file SF Pro dal pacchetto ufficiale Apple (licenza dell'utente), mai inclusi nel repo pubblico.
- [ ] Pesi usati: Regular, Medium, Semibold, Bold, Heavy, Black + corsivi.
- [ ] Numeri e timecode in font monospaziato (allineati in colonna).
- [ ] Controllo: ogni testo renderizzato usa davvero il font giusto (verifica del font caricato prima del render, il render si blocca se manca).

## 2. Input accettati
- [ ] Video parlato (talking head) in 4K, 24/25/30/60 fps.
- [ ] Solo voce registrata → video faceless.
- [ ] Video con più inquadrature (frontale, di lato, larga): riconoscere i tagli in automatico.
- [ ] Video di riferimento di uno stile nuovo → analisi misurata → nuovo preset.
- [ ] Materiali del cliente: logo (SVG/PNG), colori, font, B-roll, foto prodotto.
- [ ] Comando scritto in chat ("monta la lezione 03 in Studio verde, parole chiave verdi").
- [ ] Controlli all'ingresso: formato, durata, audio presente, volume, risoluzione; errore chiaro se qualcosa manca.

## 3. Preset di stile (ognuno con valori misurati in `stili/<nome>/STILE.md`)
- [x] `studio-verde` — approvato (SF Pro, parole chiave verdi, bagliore bianco misurato, camera concatenata).
- [ ] `neon-titoli` — didascalie bianche con bagliore, titoli due righe con bagliore colorato, tendina a barra, contatori UI.
- [ ] `titolo-elegante` — riga piccola sans + parola serif corsiva colorata che si accende in 0,25 s.
- [ ] `hormozi` — 2 righe bianco/rosso, condensato corsivo maiuscolo.
- [ ] `faceless-cinetico` — sfondi chiaro/nero alternati, piccolo + parola grande, oggetti 3D, taglio ogni 0,7 s.
- [ ] `faceless-scuro` — rosso/bianco, sfocato → a fuoco, zoom nella parola.
- [ ] `capitoli` — schede numerate, colore dalla luce della scena.
- [ ] `notizia-3-step` — titolo giornale, cartelli neri, card step, volto nel cerchio, taglio ogni 1,5 s.
- [ ] Per ogni preset: video campione, valori misurati, confronto con il riferimento, approvazione dell'utente.
- [ ] Ogni preset ha: font, dimensioni, posizioni, tempi di entrata/uscita, bagliore, colori, camera, ritmo, audio.
- [ ] Analisi di riferimento: `docs/analisi-stile-editor.md`, `docs/analisi-riferimenti-2.md`, `docs/analisi-riferimenti-3.md`.

## 4. Team di agenti (input → output → controllo)
| Livello | Agente | Input | Output | Controllo che lo rende "vero" |
|---|---|---|---|---|
| 1 | Direttore (Jarvis) | comando + file | piano a passi | ogni passo ha un file di output |
| 2 | Regista | trascrizione + preset | sezioni, parole chiave, momenti faccia/faceless | le sezioni coprono tutta la voce |
| 2 | Capo montaggio | piano | timeline | nessun buco, nessuna sovrapposizione sbagliata |
| 2 | Capo audio | timeline | piano audio | livelli misurati |
| 2 | Controllo qualità | render | ok / bocciato con motivo | sez. 8 tutta verde |
| 3 | Analista riferimenti | video di riferimento | `STILE.md` con numeri | valori misurati, non stimati |
| 3 | Sceneggiatore | trascrizione | hook, step, re-hook, CTA | struttura rispettata |
| 3 | Trascrittore | audio | parole + secondi | ±0,05 s, correzioni ortografiche |
| 3 | Tagliatore | trascrizione + audio | tagli pause/errori | nessuna sillaba tagliata, nessun click |
| 3 | Operatore camera | sezioni + parole chiave | curve di zoom/pan | nessun secondo fermo, nessun salto |
| 3 | Grafico | testi + preset | livelli scritte | safe zone, non sulla faccia, leggibile |
| 3 | Animatore faceless | concetti/numeri | scene animate | un cambio ogni 0,7–1,1 s |
| 3 | B-roll | sezioni | clip inserite | pertinenti, con diritti |
| 3 | Sound designer | timeline | effetti | ≥ 6 dB sotto la voce |
| 3 | Mixer | tracce audio | mix finale | −14 LUFS, picco ≤ −1 dB |
| 3 | Controllori | render | misure | sync, safe zone, movimento, audio |
- [ ] Ogni agente scrive nel log cosa fa, con orario e risultato vero.
- [ ] Se un controllo boccia: il lavoro torna all'agente giusto con il motivo, massimo 3 tentativi, poi chiede all'utente.
- [ ] Gli stati delle sfere (fatto / al lavoro / bocciato / in attesa) vengono **solo** dai risultati veri, mai finti.

## 5. Interfaccia (dai mockup approvati)
### Generale
- [ ] SF Pro Display, tema scuro, contrasto testo ≥ 4.5:1.
- [ ] Spaziature generose: niente testi attaccati o sovrapposti, a qualunque larghezza.
- [ ] Navigazione a schede: Team · Editor · Controlli · Clienti · Stili.
- [ ] **Nessuna animazione decorativa**: si muove solo quello che cambia davvero (stato, timeline, anteprima).
- [ ] Indicatori sempre visibili: "Collegato dal vivo" e "Premiere Pro collegato / non collegato".
- [ ] Funziona su schermo Mac e su iPhone (layout che si impila).
- [ ] Ogni errore mostrato in chiaro con cosa fare.
### Team
- [ ] JARVIS in alto, 4 capi reparto, operativi sotto ogni capo, in colonne leggibili.
- [ ] Contatori: fatti / al lavoro / bocciati / in attesa.
- [ ] Log dal vivo a destra + campo "Comando a Jarvis".
### Editor
- [ ] Anteprima grande con le scritte vere.
- [ ] Trascrizione con i secondi, parole chiave colorate, clic = salta a quel punto.
- [ ] Pannello parola selezionata: colore, bagliore, zoom in/out, light sweep, a tempo con la voce.
- [ ] Timeline a tracce: Video, Scritte, Parole chiave, Camera, Effetti, SFX, Voce; righello in secondi; playhead.
- [ ] Modifica manuale di qualsiasi elemento; annulla/ripeti.
- [ ] Pulsanti: Esporta in Premiere Pro, Render 4K.
### Controlli
- [ ] Tabella misurato / obiettivo / esito per ogni controllo.
- [ ] Confronto fianco a fianco col riferimento allo stesso secondo.
- [ ] Grafico del bagliore tuo vs nostro.
- [ ] Il video non si consegna finché c'è un rosso.
### Clienti
- [ ] Elenco clienti e progetti con stile, colore, stato, consegna.
- [ ] Nuovo progetto: cliente, stile, trascina i file, "Manda a Jarvis".
- [ ] Cartella separata per ogni cliente con i suoi materiali.
### Stili
- [ ] Card per ogni preset con anteprima, stato (approvato / da costruire), valori chiave.
- [ ] "Nuovo stile da un video" → avvia l'Analista riferimenti.

## 6. Motore di montaggio
- [ ] Trascrizione parola per parola (modello locale, tempi precisi).
- [ ] Rilevamento tagli/inquadrature e posizione della faccia per ogni fotogramma (per non coprirla).
- [ ] Taglio pause con dissolvenze brevissime (niente click).
- [ ] Scritte generate da regole del preset (non a mano): entrata, uscita, posizione, dimensione, bagliore.
- [ ] Camera: curve morbide, punch-in sulle parole chiave, scritte che seguono la camera (concatenazione dei null).
- [ ] Scene faceless e passaggi faccia ↔ animazione (flash, sfondo pieno, zoom nella parola, raffica di tagli).
- [ ] Contatori per i numeri detti; UI vera per gli strumenti nominati.
- [ ] Anteprima veloce a bassa risoluzione, render finale 4K.
- [ ] Il progetto è un file di dati (JSON) = unica fonte di verità: stesso file → stesso video.

## 7. Collegamenti
- [x] **Chat → Jarvis dal vivo** (database dell'artifact): ogni passo che eseguo aggiorna la pagina.
- [ ] Limiti del database rispettati (dimensione dei documenti, frequenza delle scritture); riconnessione automatica.
- [ ] Le modifiche dell'utente e le mie non si sovrascrivono.
- [ ] **Premiere Pro**: Mac dell'utente collegato a questa sessione (Remote Control) + ponte MCP/UXP per Premiere, oppure export XML con tagli, zoom e grafiche su livelli separati.
- [ ] Da Premiere: lettura dello stato del progetto (monitoraggio) e invio delle correzioni.
- [ ] Font SF Pro installati sul Mac.

## 8. Controlli automatici prima della consegna
- [ ] Scritte a tempo con la voce (±0,05 s) e tempo di lettura.
- [ ] Nessuna scritta sulla faccia; safe zone.
- [ ] Nessun secondo fermo (misura del movimento).
- [ ] Effetti ≥ 6 dB sotto la voce; −14 LUFS; picco ≤ −1 dB; niente distorsione.
- [ ] Ortografia (À vere, nomi giusti).
- [ ] Font giusto caricato.
- [ ] 4K, fps, peso del file (< 100 MB per GitHub).
- [ ] Confronto fianco a fianco con il riferimento quando si copia uno stile.
- [ ] Niente fotogrammi neri o rotti per sbaglio.
- [ ] Parte legale: licenze font, loghi, diritti di B-roll e immagini.

## 9. Anti-bug
- [ ] Un video campione per ogni preset, ritestato a ogni modifica.
- [ ] Un test per ogni agente + un test completo dall'inizio alla fine.
- [ ] Screenshot di ogni schermata a 3 larghezze (Mac, tablet, iPhone) a ogni versione.
- [ ] Log degli errori leggibile; ogni errore con causa e soluzione.
- [ ] Versioni salvate, si torna indietro.
- [ ] Nessuna modifica senza aver letto le regole in `CLAUDE.md` e lo `STILE.md` dello stile.
- [ ] "Fatto" = test verdi + controlli verdi + video approvato dall'utente.

## 10. Cosa serve dall'utente
- [ ] Approvazione dei mockup (o correzioni).
- [ ] 2–3 video grezzi per i test.
- [ ] Riferimenti originali in alta qualità per ogni stile nuovo.
- [ ] Mac collegato per Premiere Pro.

## 11. Ordine di lavoro
1. Approvazione mockup.
2. Motore con `studio-verde` su un video nuovo dell'utente + Jarvis che si aggiorna dal vivo.
3. Controlli automatici (sez. 8) collegati alla schermata Controlli.
4. Preset `titolo-elegante`, `neon-titoli`, `hormozi`.
5. Passaggi faccia ↔ faceless e preset faceless.
6. Collegamento Premiere Pro (Mac collegato).
7. Gestione clienti.

## 12. Direzione design v2 (richiesta utente 21 dic 2026, riferimento "AI OS")
- [ ] Look da centro di comando: fondo quasi nero, bordi sottili, etichette piccole maiuscole spaziate, tre colonne (stato a sinistra, grafo al centro, log a destra).
- [ ] **Grafo orbitale 3D al centro**: JARVIS nel nucleo, anello dei capi reparto, anello degli operativi, anello esterno di stili e strumenti; nuvole di punti per reparto = lavori fatti; ruota trascinando, clic su un agente = dettaglio.
- [ ] Colori di stato uguali ovunque: verde fatto, blu al lavoro, rosso bocciato, grigio in attesa.
- [ ] Font: SF Pro Display (non monospace); numeri con cifre tabellari.
- [ ] Colonna sinistra: lavoro in corso con barra, i 9 passi con tempi veri, progetti salvati.
- [ ] Colonna destra: "Adesso" (cosa sta facendo l'agente, a che secondo del video), log dal vivo, comando a Jarvis.
- [ ] **Editor dal vivo secondo per secondo**: mentre lavoro si vede ogni elemento che aggiungo comparire sulla timeline e nell'anteprima (scritta, parola chiave, zoom, taglio, effetto), con il secondo esatto e l'agente che l'ha messo.
- [ ] Anteprima aggiornata a ogni passo (fotogramma renderizzato vero, non disegnato).
- [ ] Progetti salvati: ogni lavoro resta con versioni, file, valori usati e video finale; si riapre e si modifica.
- [ ] Esportazione sempre da qui (render 4K + commit/push + invio file); controllo che il file esportato sia identico all'anteprima approvata.
- [ ] Ogni pulsante, finestra e campo collegato a un'azione vera; nessun pulsante finto. Elenco pulsanti → azione → verifica, testato uno per uno.
- [ ] Nulla si perde: stato in database dell'artifact + file nel repo; ripresa dopo chiusura della pagina o della chat.

## 13. Stato al 21 dic 2026 (sera)
- [x] Motore `jarvis-studio/engine/` (vedi README): trascrizione, inquadrature e volto, regia, scritte, camera, audio −14 LUFS, render 4K/60, controlli misurati, esportazione.
- [x] Stili nel motore: Studio verde, Titolo elegante, Hormozi, Neon titoli (tutti in SF Pro / New York di Apple).
- [x] Jarvis v6 (stesso link): centro di comando con grafo 3D, editor con timeline che si riempie, controlli, progetti, stili, comandi in coda.
- [x] Prova dal vivo in 4K sulla lezione: Jarvis aggiornato passo per passo.
- [ ] Stili faceless, capitoli, notizia + 3 step.
- [ ] Taglio pause, effetti sonori, B-roll.
- [ ] Premiere Pro (serve il Mac collegato).

## 14. Stato al 28 dic 2026
- [x] Animazioni dal vivo nel monitor (Scena viva): codice vero, fotogramma e scena a schermo, "Segui Claude", codice con righe nuove evidenziate.
- [x] Controllo automatico della zona Instagram, nel monitor e prima del render.
- [x] Monitor a tutta altezza per i video verticali.
- [ ] Scritte delle scene modificabili dall'editor (oggi si guardano soltanto).
- [x] Cronologia delle modifiche nell'Ispettore: ogni versione salvata, prima/dopo nel monitor, codice cambiato, "Rivedile tutte".
- [x] Pulsanti del monitor e della timeline che si accavallavano su schermi stretti.
- [ ] Live continuo mentre scrivo il codice (oggi arriva una modifica alla volta): possibile solo con il motore sul Mac.
