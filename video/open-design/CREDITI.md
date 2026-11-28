# Open Design: crediti e note

Video per @nadirdesign.ai: 4K nativo 2160×3840 e versione Instagram 1080×1920, 30 fps, 26 s.

## Fatti mostrati (dal README ufficiale di nexu-io/open-design, licenza Apache-2.0)
- Gratuito e open source.
- Crea prototipi di app, grafiche, presentazioni e video animati.
- 151 sistemi di design ispirati a marchi come Apple, Stripe e Notion.
- Si collega a Claude Code con `od mcp install claude`.

## Dimostrazioni (non risultati di Open Design)
- "Caffè Lume", il telefono, il poster, le slide e il reel sono esempi disegnati per questo video, segnalati a schermo come "Esempi dimostrativi".
- Le tessere dei 151 sistemi e i pannelli "ispirato a" Apple/Stripe/Notion sono illustrazioni, non screenshot del prodotto.

## Audio
- Voce: ElevenLabs (MarcoTrox).
- Effetti: earshot (Leonxlnx/earshot, MIT), generati in codice e sincronizzati al fotogramma; almeno 9 dB sotto la voce. Nessuna musica nel file.
- Openverse: cercato (tastiere, vetro, moschettone), ma i file di Wikimedia hanno rifiutato il download (limite di richieste), quindi nessun suono Openverse è nel mix.
- Real SFX (find_moments): usato per verificare che ogni movimento forte abbia il suo effetto all'inizio.

## Sorgenti
- `sorgenti/od.html`: scena Three.js r160, render fotogramma per fotogramma a 2160×3840.
- `sorgenti/mix_od.py`: missaggio degli effetti con abbassamento automatico sotto la voce.
