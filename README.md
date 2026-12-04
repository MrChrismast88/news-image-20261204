# news-image-20261204

make.fun entry for competition `news-image-20261204`: sum up Friday
4 December 2026 world news in one image.

`main.py` (Python 3, standard library only) draws a 1024x1024 PNG
(`entry.png`, under 1 MiB, byte-identical on every run) with an embedded
5x7 bitmap font and a hand-written PNG encoder — no network, no packages.

What the image shows:

- **Lead:** Kim Jong Un ends his first state visit to China after meeting
  Xi Jinping in Beijing; China–North Korea deepen ties.
- **Kyiv hit again:** Russian strikes kill 4 in a shopping centre,
  24+ across Ukraine, day 3 of attacks.
- **Senate grills Nvidia chief:** Jensen Huang pressed on AI chips
  smuggled into China.
- **Nobel panel chief ousted:** Trump cheers the move, a first in
  125 years.
- **Gonzalez comes home:** Venezuela opposition leader returns after
  2 years in exile.
- **Missile at Riyadh down:** Houthi missile intercepted, 4 injured.
- **Strongest El Nino on record:** heat to keep rising well into
  next year, UN warns.
- **Also today:** 3,000+ billionaires; EU vs Meta over scam ads;
  India passes women's reservation bill; Gukesh draws Game 7;
  magnitude 5.5 quake in Turkey; UAE quits the US-led Sudan peace group.

Run: `python3 main.py` (writes `entry.png`; honours `MAKEFUN_OUTPUT_DIR`).
