# The opening: the first 3 seconds

Most viewers decide at 0:01. On the user's earlier channel the retention curve fell to about 55% in the first 3 s and stayed almost flat after that. So line 1 and frame 0 decide the video, and they get written and checked before anything else.

## Line 1: the paradox

- **At most 11 words, spoken in at most 2.5 s.** Check it in `words.json` with `tools/hookcheck.py`.
- **The first word is already the story.** Never open with a year, a place or a lead-in: no "In 1902", "Back in", "Did you know", "This is the story of", "Meet". Date and place go into line 2 ("Hanoi, 1902.").
- **Two things that cannot fit together.** An action and its opposite result: _paid to kill rats → got more rats_, _eight people killed → by beer_, _cure a plague → with a band_.
- **The contradiction lands on the last word.** Put the strongest concrete noun there. It is also the end card's amber key word.
- **Concrete nouns you can picture in frame 0:** rats, beer, a band. No abstractions such as "a strange event" or "a terrible mistake".
- **Say WHAT happened, never WHY.** The how belongs to the "You see…" pivot. Line 1 opens the loop and the last 4 s close it.
- **One breath, at most one "…".** The ellipsis gives Kokoro a short beat right before the twist word. Use it once.

## Line 2: raise the stakes within 3 s

Line 2 escalates; it does not explain. Give the date and place plus the first concrete, visual detail, e.g. "Hanoi, 1902. The brand-new sewers are crawling with rats."

## Write 10 hooks with 5 formulas, score them, pick the best

| Formula              | Pattern                                             | Example                                                |
| -------------------- | --------------------------------------------------- | ------------------------------------------------------ |
| Backfire             | X tried to stop Y… and got more Y                   | This city paid people to kill rats… and got MORE rats. |
| Wrong substance      | Disaster… but not with what you think               | Eight people were killed in London… by beer.           |
| Absurd cure          | To fix a deadly problem, they used… something silly | A city tried to cure a dancing plague… with a band.    |
| Lost to the harmless | A strong side loses to something tiny or silly      | Australia declared war on birds. And lost.             |
| Number shock         | A number that cannot be true                        | One pig almost started a war between two empires.      |

Score each hook from 1 to 10 on four things, and keep only those averaging 8 or more:

1. Understood in 1 s with no context?
2. Impossible or contradictory?
3. Can frame 0 show it?
4. Does it leave a question open?

Show the user the top 3.

## Frame 0: the picture for line 1

- **The paradox is visible at frame 0 and already moving.** Rats are already running, the wave is already rolling, the dancers are already spinning. No establishing shot, no empty street, no fade-in.
- **A shocked face** at about `headWidth` 0.2 in the first shot.
- **Bright day mood.** The voice starts at 0.0 s and the music is already playing. No whoosh or hit.
- **Cut on the twist word** at about 1.5–2.5 s. The new shot shows the twist (MORE rats, the beer, the band).

## The loop

Write the end card question together with line 1. The question repeats line 1 as a question, with the same key word in amber ("Who pays for rat _tails_?" / "What if the flood was _beer_?"), and line 1 answers it.

## Checks

1. Read line 1 aloud: at most 2.5 s, and would a stranger get it?
2. After the voice: `python3 tools/hookcheck.py <project>`. It flags a slow or year-first opening.
3. Run `--stills` and look at 0.0, 1.5 and 3.0 s: can you read the paradox with the sound off?

## Before and after (our first three videos)

| Video          | Before                                                           | Problem                               | After                                                  |
| -------------- | ---------------------------------------------------------------- | ------------------------------------- | ------------------------------------------------------ |
| Rat Bounty     | In 1902, a city paid people to kill rats. And got more rats.     | "1902" eats the first second          | This city paid people to kill rats… and got MORE rats. |
| Beer Flood     | In 1814, a flood in London killed eight people.                  | the twist (beer) only comes at ~3.5 s | Eight people were killed in London… by beer.           |
| Dancing Plague | In 1518, a city tried to stop a dancing plague by hiring a band. | 13 words, 3.6 s, starts with the year | A city tried to cure a dancing plague… with a band.    |
