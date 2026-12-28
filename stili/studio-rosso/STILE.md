# Studio rosso (parlato con cambi di camera, 28 dic 2026)

Stessa famiglia di Studio blu (`stili/studio-blu/STILE.md`): SF Pro Display Semibold + parola chiave Black Italic, bagliore a tre strati, light sweep. Colore `#FF2B32`, preso dalla luce rossa sul bordo della persona.
Sorgenti: `video/muro-rosso/sorgenti/` (`comune.js` = strumenti, `scene/` = una scena per file).

- **Cambi di camera (`passo`)**: la camera parte 0,26 s prima del taglio e arriva 0,42 s dopo, con la **stessa velocita ai due lati** (circa 10 px a fotogramma, ampiezza 57 px prima e 92 px dopo). Le scritte seguono al 35% per restare nella zona Instagram. Zoom di base 1,17: mai bordi scoperti.
- **La sfocatura di movimento non guarda oltre il taglio** (nel motore): altrimenti compare una faccia doppia per un fotogramma.
- **Sfondo vero** della persona finche la frase non chiama un effetto; poi si torna.
- **Scene senza volto** legate alla frase: il muro si chiude, la scala dei gradi, il muro che esplode.
- **Passaggi**: il muro resta alla stessa scala tra una scena e l'altra; tuffo nella maglietta nera, mai nella faccia.
- **Parola rossa su sfondo rosso**: scurire dietro la parola, altrimenti non si legge.
- **Clip a 24 fps salvata a 25**: un fotogramma doppio al secondo. `strumenti/fluido.py` li toglie, ricostruisce i 60 fps e non mescola mai due inquadrature. Rallentatore sull'ultima parola.
