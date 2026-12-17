# Dark Stickman

A series style for voiceless TikTok mindset videos. Each episode is a folder here (`ep01`, `ep02`, …),
built with the same canvas generator (`epNN/sound/visuals_gen.py`).

## Format

- 1080×1920. Pure black background.
- Each episode is a compilation of **3 side-by-side comparisons of 8 s each** (24 s), with hard cuts and a hard loop back to the start.
- A question stays at the top the whole time ("WHICH ONE ARE YOU?"). Three progress dashes under it show which comparison is playing.
- Two small caps labels name the two types (e.g. COMPLAINER / FIXER). The labels carry the message, so there is no narration.
- Each comparison shows a counter under each figure (WATER 73 CM, KM 100, BOOKS 52) and, where useful, a shared timer in the middle (DAY 45, MONTH 8).
- The last ~1.5 s of each comparison shows a short lesson line under the stage (e.g. "SOMEDAY IS NOT A DAY.").

## Look

- White glowing stick figures: round caps, 17 px lines, a filled round head, soft white glow.
- One ceiling lamp with a light cone and a floor pool per side. A faint divider sits between the two sides.
- **One accent colour per comparison:** cyan for water, gold for progress/books/flags, phone-blue for screens.
- Text: JetBrains Mono, bold, letter-spaced caps. White for headlines, grey for labels.

## Brand

- The channel is **QUICK WHY**. Its logo is drawn by `brand/logo.js` (`drawLogo(g, v, cx, cy, scale, alpha)`).
- **In every video:** variant 1, the word "WHY" whose Y is a cheering stick figure, with "QUICK" small above it.
  - It sits centred as a watermark: `drawLogo(g, 1, MID, 1000, 0.7, 0.5)`, drawn after the segment.
  - Keep the area around x 430–650, y 900–1060 free of important action.
- **Profile picture:** variant 4, the round badge without the name: `brand/profilbild_quick_why.png`.

## Safe zone

- Content stays between y 230 and 1440, with nothing at the bottom (the TikTok description sits there).
- Keep the right edge clear around the UI icons.

## Motion

- Something moves from frame 0: falling drops, a walking figure, flying words.
- The figures act the trait out: shouting at the leak vs taping it, talking vs walking, scrolling vs reading.

## Sound

- **Standard from ep02 on: the brand song + SFX.** The song lives in `brand/` (`song.py`, `song.wav`).
  - 24 s, 90 bpm, A minor, Am | F | G per comparison, so every cut and the loop land on the tonic.
  - A violin hook melody (real samples, npm `tonejs-instrument-violin-mp3`) over a felt-piano arpeggio (earshot).
  - The arpeggio is 8ths in comparison 1 and 16ths after, with a pulsing octave bass from comparison 2 on.
  - A half-time beat builds over the three comparisons.
  - A fast violin run leads into each cut.
- Mix: SFX at +22.7 dB on the raw mix, the song gained to about -16.2 LUFS, limiter 0.7, giving about -14 LUFS in total.
  - Deliver as "NN Dark Stickman XX (Brand-Song Geige).mp4".
  - Re-render `brand/song.py` only when a comparison is not 8 s long.
- SFX on top: left actions panned left, right actions panned right, a swish at each cut, and a soft "good" on each lesson line.

## Rules

- Use your own comparisons and scenes only. Do not rebuild scenes from the reference accounts.
- Numbers on screen must be true or plainly symbolic. Example: 52 books = 1 hour a day for a year at ~7 h per book.
