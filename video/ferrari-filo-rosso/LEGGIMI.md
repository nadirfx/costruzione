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

# Versione con la voce dell'utente (27 dic 2026)
- File: `ferrari-voce-4k.mp4`, 2160×3840, 60 fps, 48,6 s, BT.709. Sorgenti in `sorgenti-voce/`.
- **Voce** (`voce/voce.wav`, da memo WhatsApp): `clean.py` ripara 192 campioni distorti, toglie bassi-medi (290 e 480 Hz), alza la presenza (2,8 kHz), attenua acuti e "s", livella. Velocità intatta, tolti solo 0,55 s di silenzio. Trascrizione prima/dopo identica.
- **Tempi:** `voce/allinea.py` (allineamento forzato MMS_FA) dà l'inizio esatto di ogni parola; faster-whisper sbagliava fino a 0,2 s. In `index.html` ogni elemento ha `at` = secondo della parola.
- **Suono:** `sfx.py` (effetti su `events.json`), `mix.py` (ducking, minimo 6 dB sotto la voce su ogni parola, −14 LUFS). Niente musica.
- **Rispetto alla prima versione:** 799 puntini veri (17×47) che diventano tre volte tanti su "triplo", anni 2024→2027 a scatti, sponsor/Formula 1/marchio, chiusura "commenta AI" con barra dei commenti, spinta del 3 % sulle parole chiave, sfondo sempre in movimento, schermi neri con luce rossa.
- CTA nella voce: **commenta "AI"**.
- Jarvis: `sorgenti-voce/jarvis_live.py` + `engine/manuale.py` mostrano nell'app un montaggio fatto a mano.
- **Sound design v2:** i colpi della v1 stavano sotto i 100 Hz e sul telefono sparivano (effetti a −24/−31 dB dalla voce nella banda 300–8000 Hz). Ora colpi a 4 strati con corpo a 120–260 Hz, motore a impulsi, whoosh a 3 bande; `mix.py` regola il livello parola per parola (margine ≥ 7,5 dB sulla voce, anche nelle pause).
- **Sound design v3, quello buono (28 dic 2026):** v1 e v2 erano suoni creati con il codice; l'utente ha bocciato il motore finto dell'inizio ("fastidioso, non è sound design da cinema"). Ora `sfx_cinema.py` usa solo suoni registrati di Epidemic Sound (via Higgsfield), pochi e in gerarchia; niente motori. Mix: `python3 mix.py <cartella> <effetti.npy> 0.45`.
  Apertura: onda profonda con l'auto, silenzio, colpo su LAMBORGHINI.
  Id: low_hit d106e784, boom_heavy 47d83a22, boom_deep 2f0a40ab, whoosh_med 36d506f7, whoosh_deep 689b1489, whoosh_airy fe174b5e, sand b132b974, clock d06de318, pop 9da883ac, key 67dabac0, send eda48cdb, riser fd98cb0b.
  I file dei suoni **non** vanno nel repository (è pubblico) e la licenza vale per un video: per ogni video nuovo si riscaricano.
