# Coming back is not the same as coming back to play

English · [日本語の概要](README.ja.md)

**What 4,739 real seven-day breaks on Nintendo Switch say about the gap between a returning player and a re-engaged one**

One-page version: **https://geraldine120712.github.io/openplay-pause-return/**

Live-service dashboards count returning users. In the consented play logs of Open Play, most qualifying breaks from open-ended Switch games end with a return. But a return is usually not a comeback.

![Came back vs came back to prior frequency; late returns as single visits; titles](docs/figures/reengagement.png)

- **85% of qualifying breaks end with a return within 180 days; 29% are followed by recovery to prior play frequency.** Of 4,739 breaks in open-ended titles (909 players, at least 4 active days in the prior 4 weeks), 85.4% [84.0, 86.7] ended with a return before day 180. Only 29.4% [27.7, 30.9] were followed by two weeks at the player's prior frequency. With each player weighted equally, the figures are 71.8% and 20.5%.
- **The later the return, the more often it is a single visit.** Comparing the same titles and prior activity, returns after 30–179 days are a one-day visit 47.9% of the time, against 27.8% for returns after 7–13 days (**+20.1 points [+15.9, +23.9]**). They come back to prior frequency 13.6 points less often [−17.3, −9.7].
- **Titles differ in what happens after the return, not in getting players back.** About 90% of qualifying breaks in Mario Kart 8 Deluxe and the Mario Party titles end with a return, but only 25–31% of those returns turn into play at the old frequency. Splatoon 3, Animal Crossing and Smash Bros. keep 38–42%.
- **This is the project's eighth stage.** Earlier findings, including a one-year return analysis and silence windows by live-service subtype and title, and the claims withdrawn after an independent review, are kept in [How this project got here](#how-this-project-got-here).

These are associations. They describe what tends to happen, not what a notification or an event would cause.

## Two numbers, not one

For each player and title, a *break* starts after 7 days without playing it. Then two questions are asked:

1. **Did they come back?** First session of the title before day 14, 30, 90 or 180.
2. **Did they come back to play?** In the 14 days from the first return, were they active at least as often as in the 28 days before the break? (Active days ≥ half the prior count; an active day is an occupied 24-hour bin, counted the same way on both sides.)

Every break in the cohort is observed for at least 194 days afterwards, so the denominator never changes across horizons.

| Open-ended titles, first return before | Day 14 | Day 30 | Day 180 |
|---|---|---|---|
| Came back (each break) | 36.6% | 60.1% | 85.4% |
| Came back to prior frequency (each break) | 14.2% | 22.2% | 29.4% |
| Came back (each player equal) | 24.6% | 43.0% | 71.8% |
| Came back to prior frequency (each player equal) | 8.4% | 13.5% | 20.5% |

Player-equal rates average each player's proportion of qualifying breaks with the outcome. They are not the percentage of unique players who returned at least once.

Between day 30 and day 180, another quarter of breaks see a return, but only 7 points more of them come back to prior frequency. Among breaks ending with a return before day 180, 36% were followed by exactly one active day in the next two weeks (each break counted once).

Full tables, with intervals and a third estimand (each player's first break): [`reengagement/RESULTS.md`](reengagement/RESULTS.md).

## Late returns are visits

| In the 14 days after the first return | Back after 7–13 days | Back after 30–179 days | Late − early |
|---|---|---|---|
| One active day only | 27.8% | 47.9% | +20.1 [+15.9, +23.9] |
| In between | 31.0% | 24.5% | −6.5 [−9.6, −3.2] |
| Back to prior frequency | 41.2% | 27.6% | −13.6 [−17.3, −9.7] |

The comparison uses 2,550 returns in 19 title × prior-activity cells where both kinds of return occur, standardized to the same mix. It is not an experiment: late returners may differ in life circumstances, tenure, or what the game released in between.

A further exploratory pattern: after a short break, players who had been very active come back very active (4.9 active days in 14, against 3.2 for light players). After a long break, both groups come back at about 2.4–2.9 days. Across players this is clear (interaction −0.45 [−0.70, −0.18] per 5 prior days). Within the same player and title it is borderline (−0.42 [−0.80, −0.04]; an audit's alternative specification crosses zero). So it is not established that a long gap erases a person's own habit.

## Which titles turn returns into play

Re-engaged share of returners by day 180, standardized to a common prior-activity mix:

| Title | Breaks | Came back by day 180 | Back to prior frequency, of those who came back | One-day visits |
|---|---|---|---|---|
| Splatoon 3 | 429 | 89% | 42% [36, 47] | 27% |
| Animal Crossing NH | 1,426 | 82% | 38% [35, 42] | 33% |
| Smash Bros. Ultimate | 512 | 90% | 38% [33, 42] | 30% |
| Mario Kart 8 Deluxe | 1,057 | 89% | 30% [27, 33] | 41% |
| Switch Sports | 164 | 86% | 27% [19, 34] | 48% |
| Mario Party Jamboree | 274 | 90% | 25% [19, 32] | 44% |

These are cases to investigate, not explanations. One hypothesis: party and casual titles are played on occasions (visitors, holidays), while Splatoon 3 and Animal Crossing run on their own schedules (seasons, daily loops). Calendar dates could test this; the table does not.

Splatoon 3's position depends on counting. Unstandardized, 40% of its returns per break come back to prior frequency, but 26% when only each player's first break counts (103 players): a few players pause and return many times. Mario Kart 8 Deluxe is low under every estimand.

## What it means for a live-ops team

| Finding | Supports | Does not support |
|---|---|---|
| 85% of breaks end with a return; 29% are followed by recovery to prior frequency | Reporting reactivations and re-engagement as separate KPIs; judging a win-back campaign by the second | Treating a returning-user count as recovered engagement |
| Late returns are more often single visits | Expecting a long-lapsed cohort to return mostly as visitors; planning what the first session after a long gap offers | "Win-back must happen early". A low natural rate after a long gap says nothing about what an intervention would do; that needs a randomized test |
| Titles differ in conversion, not in return | Looking at post-return engagement per title before copying a reactivation playbook from one title to another | Ranking titles by design quality: title-level logs cannot tell a party from a PvP session from a check-in |

## How this project got here

The current headline is the eighth stage of this project. Each stage answered the previous one's weak point, and several conclusions along the way were later revised or withdrawn. They are kept here on purpose.

**Revision record:** [REVISIONS.md](REVISIONS.md). Expand the sections below for the project history, earlier findings, and the original wording of revised or withdrawn claims.

<details>
<summary>Eight stages: questions, findings and current status</summary>

| # | Stage | Question | What it found at the time | Status now |
|---|---|---|---|---|
| 1 | Prediction study ([`steam_v04/`](steam_v04/), [`switch_v05/`](switch_v05/)) | At the moment a 7-day break is confirmed, does anything beyond the game's own recent play predict a return? | Rhythm, other games and weekly timing add **less than 1%**. In 1 of 6 silent Steam weeks the player was on Switch | **Holds** |
| 2 | "That sounds dumb": recent play dominates almost any behaviour series ([`game_types/`](game_types/)) | Where does "recent play predicts return" break? | Within the same title it is weaker in **story games** (log-odds slope +0.22 Steam, +0.17 Switch) | **Holds**, but mostly the obvious reason: players finish them |
| 3 | "Isn't that just finishing the game?" | Does the < 1% result depend on story games? | Refit on replayable Steam games only: **+0.59%** [0.21, 1.00], still at most 1% | **Holds** |
| 4 | Three intuitions about why players don't return | Burnout before the break? A short first session as a warning? A story game in between? | Burnout "not established"; short first sessions "not a warning sign"; story games in between "pull players away" | **All three withdrawn or not supported** (below) |
| 5 | One year out ([`live_service/`](live_service/RESULTS.md)) | Do heavy players come back eventually? | Open-ended **91.7%** vs story **72.0%** within a year (Switch, 8+ prior days) | **Revised**: story 67.4% once the Pokémon titles are labelled correctly |
| 6 | Pivot to live service: "story findings are obvious and useless for live ops" ([`live_service/`](live_service/RESULTS.md)) | How long can a player stay silent and still come back, by subtype and named title? | Competitive titles keep the window open longest: Steam PvP 47% back within 30 days after 14 silent days; Switch Smash 58%, Splatoon 3 59%. Story about 22–30% | **Holds as description**. Single-threshold rankings demoted; interval rule, labels and weighting corrected |
| 7 | Titles that differ from their peers ([`live_service/`](live_service/RESULTS.md#4-titles-that-differ-from-their-peers)) | Which titles behave unlike their own subtype? | Balatro +23, Helldivers 2 +19, PEAK +15 points above peers; Schedule I −14 | **Exploratory**: cases to investigate, about 2 of 41 expected by chance |
| 8 | Independent audit and review ([`reengagement/`](reengagement/)) | Does a return mean the player is back? | 85% of qualifying breaks end with a return within 180 days; 29% are followed by recovery to prior play frequency | **Current main line** |

</details>

<details>
<summary>Earlier findings that still stand</summary>

### Earlier findings that still stand

**Recent play is almost all you need for prediction** (stage 1). Each block of information was added to the same model and evaluated once on a later period:

![Prediction gains](docs/figures/overview.png)

| Added information | Relative Brier gain | 95% interval |
|---|---|---|
| Steam: personal rhythm + activity in other games | +0.36% | −0.02% to +0.73% |
| Switch: personal rhythm + activity in other games | +0.20% | −0.11% to +0.54% |
| Switch: day-of-week × time-of-day regularity | −0.03% | −0.09% to +0.03% |

**The rule is weaker in story games** (stage 2). Odds of return per doubling of prior play days, within the same title:

| | Story | Open-ended | Difference (log-odds slope) |
|---|---|---|---|
| Steam | ×1.24 | ×1.45 | +0.22 [0.11, 0.30] |
| Switch | ×1.40 | ×1.57 | +0.17 [0.10, 0.23] |

**Silence on one platform is not churn** (stage 1). Among 655 players with records on both platforms, the player was playing on Switch in 16.6% [13.5, 20.2] of 1,386 silent Steam weeks.

**Competitive live-service titles keep lapsed players reachable longest** (stage 6). Heavy players silent for 14 days, back within the next 30:

![By subtype](docs/figures/live_subtypes.png)

**Some titles beat their own genre** (stage 7):

![Titles minus peers](docs/figures/live_titles_vs_peers.png)

</details>

<details>
<summary>Claims revised or withdrawn after review</summary>

### Claims that did not survive, as first written

> *"A short first session after coming back means they're about to leave." The opposite. On Switch, when a returning player's first session in a replayable game is less than half their usual length, they are **3.6 points less likely** to vanish for the next 14 days (95% interval −7.1 to −0.1). Short sessions look like routine check-ins, not disappointment.*

**Withdrawn.** A restart within 24 hours counted as continued play, and short first sessions are often followed by exactly that and nothing more (15.7% vs 6.9%). Excluding the first 24 hours, short first sessions go with *more* disappearance: +5.0 points [+1.1, +9.2].

> *"Players who binge right before a break have burned out." It looked true at first: in replayable games, breaks preceded by a late burst of play came back less often. But on Steam, 77% of those bursts belong to players first seen less than four weeks earlier… Not established.*

**Withdrawn as a reading.** The groups were a single share of prior days in the last week. It labels steady weekly play as "cooling", and cannot put anyone with 11+ prior active days into "late burst". The numbers are unchanged, but they say nothing about burnout.

> *"Playing a story game in between is just a palate cleanser." On Steam, breaks spent mostly on a story game come back 19.3% of the time, as rarely as breaks spent on a newly started live-service game (19.1%).*

**Not supported.** Story destinations were not split into recently played vs new, so game type was confounded with novelty. Splitting both, a destination new in the last 28 days goes with less return (−3.5 points [−5.2, −1.8]); being a story game adds little.

> *"It depends on whether the game has an ending."* (the earlier headline)

**Holds, demoted.** The within-title result was reproduced by the audit, but it mostly says that players finish story games.

All corrections, with old and new numbers: [REVISIONS.md](REVISIONS.md).

</details>

## How it was done

- **Data.** [Open Play](https://github.com/digital-wellbeing/open-play), a University of Oxford research project with real play records shared under consent, pinned to commit `7e55b04`. Switch sessions cover Nintendo first-party titles. Steam records only changes in cumulative playtime.
- **"No record" vs "not playing".** Only periods in which an account was plausibly observable are used; every follow-up is censored at the end of the account's coverage.
- **Honest uncertainty.** Repeated breaks by one player are not independent, so every interval resamples players, not breaks. Where players with many breaks could drive a result, the estimate is also shown with each player weighted equally, and with each player's first break only.
- **Revised in the open.** Protocols ([Steam](steam_v04/PROTOCOL_en.md), [Switch](switch_v05/PROTOCOL_en.md)) were written before the prediction study. Every later correction is logged in [REVISIONS.md](REVISIONS.md), and superseded tables are kept.

## Limitations

- **Exploratory.** The re-engagement analysis follows definitions corrected after review. It was not pre-registered, and no new period was held out.
- **Switch only for re-engagement**, and Nintendo first-party titles only. The cohort needs half a year of observation after the break.
- **The re-engagement bar rises with prior frequency.** A player active on all 28 prior days must be active on all 14 days afterwards. Mean active days are reported alongside for that reason.
- **Steam observation is short** (3–12 months per account), so Steam silence curves stop around day 45, and the re-engagement funnel could not be built for Steam.
- **Selection.** Participants chose to share their data and may not represent all players.
- **No causal claims.** Nothing here shows what a notification, update or event would cause.

## Repository layout

```
reengagement/   Main line: came back vs came back to play (Switch)
live_service/   Silence and return by live-service subtype and title; titles vs peers
game_types/     Follow-up by game type (story vs open-ended)
steam_v04/      Steam prediction study (code, protocol, results, aggregate outputs)
switch_v05/     Switch replication and cross-platform check
scripts/        data download, full run, overview figure
docs/           one-page version (GitHub Pages)
REVISIONS.md    corrections after independent review
```

Each folder's README describes its files. The protocols were originally written in Chinese (`PROTOCOL.md`) and are kept unchanged as the record, with English translations in `PROTOCOL_en.md`.

## Reproducing

```bash
python -m pip install -r steam_v04/requirements.txt
bash scripts/run_all.sh
```

**Use the versions in requirements.txt.** pandas 3.x changed the internal datetime unit, which breaks the day arithmetic in the prediction studies; `run_all.sh` checks this and stops.

`run_all.sh` runs: data download (verified by SHA-256) → Steam study → Switch study → game-type follow-up → live-service silence → re-engagement → figures. A full run takes about a quarter of an hour on CPU.

## Data and ethics

The data are not included here. Open Play data are released under CC0 with **a clause prohibiting re-identification of participants** ([DATA_LICENSE_OpenPlay.txt](DATA_LICENSE_OpenPlay.txt)). Files with player IDs or per-break timestamps are not published either; only aggregate results are. Rerunning the pipeline regenerates them locally.

## Use of generative AI

Generative AI was used for implementing, reviewing, and documenting the code. The research questions, analysis decisions, interpretation of results, and limitations are my own.
