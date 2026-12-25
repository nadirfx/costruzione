# Ferrari · stile Filo rosso (prova, senza voce)

- File: `ferrari-filo-rosso-4k.mp4`, 2160×3840, 60 fps, 34 s, sound design di soli effetti (niente musica), −14,3 LUFS, picco −1,2 dB, con rombo del motore all'entrata delle auto e riverbero. Effetti generati da `sorgenti/sfx.py` sui tempi esatti delle animazioni (`sorgenti/events.json`): whoosh sul filo, colpo sotto ogni parola chiave, tic delle lettere e dei contatori, boom sugli schermi neri, riser e campanello sulla CTA.
- Sorgente: `sorgenti/index.html` (ogni fotogramma è calcolato dal tempo, render con Playwright). I font Apple vanno in `sorgenti/fonts/` (non nel repo).
- Stile: analisi in `docs/analisi-faceless-filo-rosso.md`.

## Script a schermo
1. questa è una LAMBORGHINI → e questa è una FERRARI → ma c'è una cosa che NON TORNA
2. Ferrari vende +2.893 auto in più (barre 10.747 / 13.640) → ma incassa ×2,2 (3,2 / 7,1 mld €)
3. e i motivi sono 3
4. MOTIVO 1 il numero LIMITATO → ordini già pieni fino al 2027 → devi ASPETTARE → e più aspetti / più la desideri
5. MOTIVO 2 la Ferrari DELLE FERRARI → F80 3.600.000 € → 799 PEZZI, e le richieste erano il triplo → ogni Ferrari è un GRADINO
6. MOTIVO 3 non vende solo AUTO → sponsor, Formula 1 e marchio 670 mln € (2024)
7. Ferrari non vende auto / vende l'attesa → SEGUI @nadirdesign.ai

## Fonti dei numeri
- Ferrari FY2025: 13.640 auto consegnate, ricavi 7.146 mln € — https://cdn.ferrari.com/cms/network/media/pdf/2026_02_10%20-%20Ferrari%20FY%202025%20Results%20Press%20Release.pdf
- Lamborghini 2025: 10.747 auto, ricavi 3,20 mld € — https://www.lamborghini.com/en-en/news/lamborghini-achieves-record-growth-2025
- Ferrari 2024: sponsor, commerciale e marchio 670 mln € — https://ferrari.com/en-EN/corporate/articles/2024-full-year-and-fourth-quarter-financial-results
- Ordini pieni fino al 2027 (primo semestre 2026) — https://www.motor1.com/news/803305/ferrari-sold-out-through-2027/
- F80: 3,6 mln €, 799 pezzi, richieste tre volte la produzione — https://www.bloomberg.com/news/articles/2024-10-17/ferrari-unveils-first-supercar-in-11-years-costing-3-6-million , https://clubalfa.it/en/ferrari-f80-all-799-available-units-already-sold-out-2-8-billion-collected-11068

## Foto delle auto
- Mandate dall'utente il 25 dic 2026, scontornate con rembg (isnet) e ingrandite: `sorgenti/img/lambo.png` (vernice portata ad arancione per distinguerla dalla Ferrari) e `sorgenti/img/ferrari.png` (LaFerrari).
- La LaFerrari NON è usata nella scena della F80 (sarebbe un'auto sbagliata): la F80 è solo tipografia e numeri.
- Le foto sorgenti sono piccole (circa 600 px) e la Lamborghini ha watermark deboli di pngtree.
