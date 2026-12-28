# Jarvis in diretta (dal Mac)
La stessa pagina Jarvis, letta dai file del Mac: ogni salvataggio di `scene/*.js` o `comune.js` arriva in circa 0,1 s (codice) e 0,35 s (animazione); il render mostra tutti i fotogrammi, uno dopo l'altro.
- `ponte.py prepara <sorgenti> <id> "Nome"` copia un progetto in `~/JarvisMotore/vivo/<id>`; `ponte.py avvia <id>` apre `http://localhost:8787/#editor`.
- Prima di salvare scrivi `diretta.json` `{"nota":"cosa cambio","pct":40}`: diventa la riga della cronologia. **Una modifica per salvataggio**, codice su più righe corte, così l'utente vede il video crescere pezzo per pezzo.
- Render: `scena.monta(<cartella>)`, poi `node render.js <cartella> 2 4` → `finale-4k.mp4`.
- Si apre solo da questo computer, non esegue comandi, legge solo dentro `vivo/`.
