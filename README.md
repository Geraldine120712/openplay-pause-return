# Will they come back? It depends on whether the game has an ending.

**What 73,000 real seven-day breaks on Steam and Nintendo Switch say about who returns, and why the usual stories about it don't hold up**

One-page version: **https://geraldine120712.github.io/openplay-pause-return/**

Every retention team knows the rule: *the more someone played recently, the more likely they are to come back.* I tested it on the consented play logs of 2,545 Steam and 1,613 Switch players. The rule holds, until the game has an ending.

![Return rate after a 7-day break, by recent play and game type](docs/figures/return_by_type.png)

- **In replayable games, the most engaged players come back 40% (Steam) and 45% (Switch) of the time** after a week away (12–17 days played in the previous 28). **In story games, only 25% and 29% do.** The curve flattens: past a point, playing more stops predicting a return, because many of those players are probably done. The gap holds when each title is compared only with itself.
- **Three intuitive explanations failed:** "they burned out", "a short first session means they're leaving", and "a story game in between is just a palate cleanser" ([below](#three-intuitions-that-didnt-survive)).
- **Fancier signals don't beat the simple rule.** Personal play rhythm, activity in other games and weekly timing improve prediction by **less than 1%** over recent play alone, on both platforms.
- **Silence is not churn.** In **1 in 6** weeks with no Steam activity at all, the same person was playing on Switch.

## The rule, and where it breaks

For each player and game, a *break* starts when the player has not touched that game for 7 days. The question is whether they come back to it in the next 7 days.

In both kinds of game, a player who had touched the game on only one day in the previous month comes back about 10–12% of the time. After that the two kinds diverge. Comparing breaks within the same title (logistic regression with one fixed effect per title, intervals from resampling players), each doubling of prior play days multiplies the odds of return by:

| | Story / campaign | Open-ended / replayable | Difference (log-odds slope, 95% interval) |
|---|---|---|---|
| Steam | ×1.24 | ×1.45 | +0.22 (0.11 to 0.30) |
| Switch | ×1.40 | ×1.57 | +0.17 (0.10 to 0.23) |

So the gap is not because Pokémon or Baldur's Gate 3 happen to have unusual players: within one title, extra play predicts return more weakly when the game has an ending.

Game types come from each Steam title's six most-voted store tags and from hand labels for the main Switch titles. The full list is in [`game_types/outputs/title_type_labels.csv`](game_types/outputs/title_type_labels.csv).

## Three intuitions that didn't survive

| The intuition | What the data say |
|---|---|
| **"Players who binge right before a break have burned out."** | It looked true at first: in replayable games, breaks preceded by a late burst of play came back less often. But on Steam, 77% of those bursts belong to players first seen less than four weeks earlier: newcomers trying a game, not veterans burning out. Accounting for that, the effect disappears on Steam (odds ratio 1.02). On Switch a weak version survives among long-time players (0.81, interval up to 1.01). Not established. |
| **"A short first session after coming back means they're about to leave."** | The opposite. On Switch, when a returning player's first session in a replayable game is less than half their usual length, they are **3.6 points *less* likely** to vanish for the next 14 days (95% interval −7.1 to −0.1). Short sessions look like routine check-ins, not disappointment. |
| **"Playing a story game in between is just a palate cleanser."** | On Steam, breaks spent mostly on a story game come back **19.3%** of the time, as rarely as breaks spent on a newly started live-service game (19.1%). Players who rotated back to a game they were already playing return more (22.6%), and those with no other play at all return most (27.2%). This holds with prior activity and time spent on other games held equal. |

These are associations, not effects: they say what tends to precede a return, not what causes one.

## Fancy signals don't beat the simple rule

Before the game-type analysis, the main study asked a prediction question: at the moment a 7-day break is confirmed, does anything beyond the game's own recent history help predict a return? Each block of information was added to the same model, evaluated once on a later period.

![Prediction gains](docs/figures/overview.png)

| Added information | Gain (relative Brier improvement) | 95% interval |
| --- | --- | --- |
| Steam: personal rhythm + activity in other games | +0.36% | −0.02% to +0.73% |
| Switch: personal rhythm + activity in other games | +0.20% | −0.11% to +0.54% |
| Switch: day-of-week × time-of-day regularity | −0.03% | −0.09% to +0.03% |

Every upper bound is below 1%. This is the classic recency/frequency result from customer-base analysis, reproduced on games: once you know how recently and how often someone played, the finer structure adds little. It also survives removing story games: refit on replayable games only, the gain on Steam is +0.59% (0.21% to 1.00%), still at most 1%.

## The player you can't see

Among 655 players with records on both platforms, there were 1,386 seven-day windows (477 players) with no Steam activity at all. In **16.6%** of them (95% interval 13.5–20.2%), the player was playing on Switch during the same week. Switch records cover Nintendo titles only, so the true share of play elsewhere is probably higher. This is concurrent play, not proof of "switching".

## What it means for a live-ops team

| Finding | Supports | Does not support |
| --- | --- | --- |
| Recent play predicts return far better in replayable than in story games | Different win-back expectations per game type. For story games, a heavy player going quiet may simply have finished; sequels, DLC and new games may matter more than reminders | Treating all quiet heavy players as at-risk churners |
| Recency and frequency are enough for return prediction | A simple segmentation (recent days played) before building cross-title or cross-platform pipelines | Deciding who should get a notification: likely returners may return anyway. That needs a randomized test |
| Short first sessions after return are not a warning sign | Not over-reading a quick check-in | Claims about what makes the first session after return "good" |
| Silence on one platform is not churn | Defining churn per person where identity can be linked; expecting single-platform churn to be overstated | "They switched to the competitor" |

## How it was done

- **Data**: [Open Play](https://github.com/digital-wellbeing/open-play), a University of Oxford research project with real play records shared under consent, pinned to commit `7e55b04`. Steam: 36,429 breaks. Switch: 36,785 breaks, Nintendo titles only.
- **"No record" vs "not playing"**: Steam only records changes in cumulative playtime, and nothing while a profile is private. I reconstructed the periods each account was plausibly observable and kept only breaks whose whole window fell inside one.
- **No look-ahead**: predictions use only what was known when the break was confirmed. Models are trained on the past and evaluated once on a later period.
- **Honest uncertainty**: repeated breaks by one player are not independent, so every interval resamples players, not breaks.
- **Pre-specified, then revised in the open**: protocols were written before fitting ([Steam](steam_v04/PROTOCOL_en.md), [Switch](switch_v05/PROTOCOL_en.md)); a later quality-check fix is documented with the earlier results kept.

## Limitations

- **Exploratory.** The prediction test period had been looked at before; the game-type analysis tried several cuts, none pre-registered.
- Game types come from store tags and hand labels, not an official taxonomy; some titles are misclassified.
- Switch records cover Nintendo titles only.
- Participants chose to share their data and may not represent all players.
- Everything here is association or prediction. None of it shows what a notification, an update or a game design change would cause.

## Repository layout

```
steam_v04/      Steam prediction study (code, protocol, results, aggregate outputs)
switch_v05/     Switch replication and cross-platform check (same)
game_types/     Follow-up: where the rule breaks, by game type
scripts/        data download, full run, overview figure
docs/           one-page version (GitHub Pages)
```

Each folder's README describes its files. The protocols were originally written in Chinese (`PROTOCOL.md`) and are kept unchanged as the record, with English translations in `PROTOCOL_en.md`.

## Reproducing

The analysis ran on Python 3.12 with the versions pinned in requirements.txt; a full run takes a few minutes to a quarter of an hour on CPU.

```bash
python -m pip install -r steam_v04/requirements.txt
bash scripts/run_all.sh
```

**Use the versions in requirements.txt.** pandas 3.x changed the internal datetime unit, which breaks the day arithmetic in the main analysis code (`run_all.sh` checks this and stops). `run_all.sh` runs data download (verified by SHA-256) → Steam study → Switch study → game-type follow-up → figures.

## Data and ethics

The data are not included here. Open Play data are released under CC0 with **a clause prohibiting re-identification of participants** ([DATA_LICENSE_OpenPlay.txt](DATA_LICENSE_OpenPlay.txt)). Files with player IDs or per-break timestamps are not published either; only aggregate results are. Rerunning the pipeline regenerates them locally.

## Use of generative AI

Generative AI (ChatGPT, Claude) was used for implementing, reviewing, and documenting the code. The research questions, analysis decisions, interpretation of results, and limitations are my own.
