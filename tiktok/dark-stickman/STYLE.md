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

- For original episodes, use your own comparisons and scenes. For remakes, see "References" below.
- Numbers on screen must be true or plainly symbolic. Example: 52 books = 1 hour a day for a year at ~7 h per book.

## Since ep22: one scene, sound effects only

From ep22 on, most episodes are a single 24 s scene instead of three 8 s comparisons. Many remake an
uploaded reference in this style, with the QUICK WHY figure and logo.

- **Story shape:** the weak side and the hero side do the same task at the same time. The weak side
  fails or stalls; the hero side keeps going and wins. Name both sides with small caps labels
  (EGO / DISCIPLINE, OVERTHINKER / DOER, PERFECTIONIST / ACTION TAKER).
- **Hero figure:** the hero always glows gold (`#ffc94a`). Everyone else is white.
- **No flash-forward** of the ending at the start. Start in the action at frame 0.
- **Excuse bubbles:** the weak side speaks in short white rounded speech bubbles with dark text
  ("TOO HIGH.", "MAYBE TOMORROW.", "NOT YET."). Each bubble gets a pop sound.
- **Counters** carry the score: FAILS 0 vs 4, #1 vs #15, tries vs mastered.
- **Payoff:** the hero's win gets a gold beat (spotlight, ring burst, sparkles, small zoom-in) and the
  closing line ends in gold ("DONE IS BETTER / THAN PERFECT.", "NO FAILS, / NO PROGRESS.").
- **Money and status comparisons** (worker vs boss, where your work goes) belong in the scenes.
- **Smooth motion:** pose changes blend over ~0.35 s with `mixP`, and arms reach their targets with
  two-bone IK (`ik2` / `armTo`). Keep heads clear of props.
- **Zoom:** the whole set is drawn under one zoom (`ZS` around 1.2–1.3) so the figures fill the frame.

### Text placement (trial in ep33 and ep34)

The top lines sit low, directly above the picture, instead of at y 118/192, because TikTok's top bar
covers them. This is being tried and has not been confirmed as the standard yet.

### Sound

- From 2026-12-06 each new episode ships as **"NN Dark Stickman XX (nur SFX).mp4"**: sound effects only,
  no music.
- SFX are made with `earshot make` and placed in a small Python mix (`sound/mix_split.py` has the mixlib
  inlined).
- Master with `loudnorm=I=-16:TP=-1.5:LRA=11`, AAC 192k at 48 kHz, exactly 24 s.

### Captions

Use two short lines, then "Follow for videos like this every day.", then
`#motivation #mindset #discipline #selfimprovement #fyp`. Never end with "part 2" or "check bio".

### References

- Remakes may copy the idea and the motion of the reference.
- Never copy the creator's watermark or handle, third-party images, or the platform outro.
