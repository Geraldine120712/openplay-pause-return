# Coming back is not the same as coming back to play

**What 4,739 real seven-day breaks on Nintendo Switch say about the gap between a returning player and a re-engaged one**

One-page version: **https://geraldine120712.github.io/openplay-pause-return/**

Live-service dashboards count returning users. In the consented play logs of Open Play, most players who take a week off an open-ended Switch game do come back. But a return is usually not a comeback.

![Came back vs came back to prior frequency; late returns as single visits; titles](docs/figures/reengagement.png)

- **85% come back within half a year; 29% come back to how they played before.** Of 4,739 breaks in open-ended titles (909 players, at least 4 active days in the prior 4 weeks), 85.4% [84.0, 86.7] ended with a return before day 180. Only 29.4% [27.7, 30.9] were followed by two weeks at the player's prior frequency. With each player weighted equally, the figures are 71.8% and 20.5%.
- **The later the return, the more often it is a single visit.** Comparing the same titles and prior activity, returns after 30–179 days are a one-day visit 47.9% of the time, against 27.8% for returns after 7–13 days (**+20.1 points [+15.9, +23.9]**). They come back to prior frequency 13.6 points less often [−17.3, −9.7].
- **Titles differ in what happens after the return, not in getting players back.** Mario Kart 8 Deluxe and the Mario Party titles get about 90% of lapsed players back, but only 25–31% of those returns turn into play at the old frequency. Splatoon 3, Animal Crossing and Smash Bros. keep 38–42%.
- **Two earlier headline claims are withdrawn after an independent review** ("a short first session is not a warning sign", "pre-break burnout"). Details in [REVISIONS.md](REVISIONS.md).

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

Between day 30 and day 180, another quarter of breaks see a return, but only 7 points more of them come back to prior frequency. Among everyone who came back before day 180, 36% played on exactly one day in the following two weeks.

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
| 85% come back; 29% come back to play | Reporting reactivations and re-engagement as separate KPIs; judging a win-back campaign by the second | Treating a returning-user count as recovered engagement |
| Late returns are more often single visits | Expecting a long-lapsed cohort to return mostly as visitors; planning what the first session after a long gap offers | "Win-back must happen early". A low natural rate after a long gap says nothing about what an intervention would do; that needs a randomized test |
| Titles differ in conversion, not in return | Looking at post-return engagement per title before copying a reactivation playbook from one title to another | Ranking titles by design quality: title-level logs cannot tell a party from a PvP session from a check-in |

## Corrections

An independent audit and a follow-up review in December 2026 re-ran everything from the same inputs and reproduced the numbers. They also found definitions and readings that did not hold. Main changes ([REVISIONS.md](REVISIONS.md)):

- **"A short first session after a return is not a warning sign": withdrawn.** It counted a restart within 24 hours as continued play. Excluding that first day, short first sessions go with *more* disappearance (+5.0 points [+1.1, +9.2]).
- **"Burnout before a break": withdrawn.** The "cooling / late burst" groups were a single share that labels steady weekly play as cooling, and cannot label anyone with 11+ prior active days as a late burst.
- **"A story game in between pulls players away": not supported.** Novelty in what was played during the break fits better than game type.
- **Recovery after return: rebuilt.** The same measure of active days is now used before and after, with fixed horizons ([`reengagement/`](reengagement/)).

## Earlier results in this repository

**Recent play predicts return; finer signals add little** ([`steam_v04/`](steam_v04/), [`switch_v05/`](switch_v05/)).
- The first study asked whether anything beyond a game's own recent history predicts a return after a 7-day break. Personal play rhythm, activity in other games and weekly timing improve prediction by less than 1% on both platforms (Steam +0.36% [−0.02, +0.73]; Switch +0.20% [−0.11, +0.54]). That analysis used 36,429 Steam and 36,785 Switch breaks.
- The protocols were written before fitting.

![Prediction gains](docs/figures/overview.png)

**Recent play predicts return more weakly in story games** ([`game_types/`](game_types/)). Within the same title:

| | Odds of return per doubling of prior days, story | Open-ended | Difference (log-odds slope) |
|---|---|---|---|
| Steam | ×1.24 | ×1.45 | +0.22 [0.11, 0.30] |
| Switch | ×1.40 | ×1.57 | +0.17 [0.10, 0.23] |

This was the earlier headline. It holds, but most of it is the obvious explanation: players finish story games.

**Silence on one platform is not churn.** Among players with records on both platforms, in 16.6% [13.5, 20.2] of the 1,386 weeks with no Steam activity at all, the player was playing on Switch.

## How it was done

- **Data.** [Open Play](https://github.com/digital-wellbeing/open-play), a University of Oxford research project with real play records shared under consent, pinned to commit `7e55b04`. Switch sessions cover Nintendo first-party titles. Steam records only changes in cumulative playtime.
- **"No record" vs "not playing".** Only periods in which an account was plausibly observable are used; every follow-up is censored at the end of the account's coverage.
- **Honest uncertainty.** Repeated breaks by one player are not independent, so every interval resamples players, not breaks. Where players with many breaks could drive a result, the estimate is also shown with each player weighted equally, and with each player's first break only.
- **Revised in the open.** Protocols ([Steam](steam_v04/PROTOCOL_en.md), [Switch](switch_v05/PROTOCOL_en.md)) were written before the prediction study. Every later correction is logged in [REVISIONS.md](REVISIONS.md), and superseded tables are kept.

## Limitations

- **Exploratory.** The re-engagement analysis follows definitions corrected after review. It was not pre-registered, and no new period was held out.
- **Switch only for re-engagement**, and Nintendo first-party titles only. The cohort needs half a year of observation after the break.
- **The re-engagement bar rises with prior frequency.** A player active on all 28 prior days must be active on all 14 days afterwards. Mean active days are reported alongside for that reason.
- **Selection.** Participants chose to share their data and may not represent all players.
- **No causal claims.** Nothing here shows what a notification, update or event would cause.

## Repository layout

```
reengagement/   Main line: came back vs came back to play (Switch)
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

`run_all.sh` runs: data download (verified by SHA-256) → Steam study → Switch study → game-type follow-up → re-engagement → figures. A full run takes about a quarter of an hour on CPU.

## Data and ethics

The data are not included here. Open Play data are released under CC0 with **a clause prohibiting re-identification of participants** ([DATA_LICENSE_OpenPlay.txt](DATA_LICENSE_OpenPlay.txt)). Files with player IDs or per-break timestamps are not published either; only aggregate results are. Rerunning the pipeline regenerates them locally.

## Use of generative AI

Generative AI (ChatGPT, Claude, Gemini) was used for implementing, reviewing, and documenting the code. The research questions, analysis decisions, interpretation of results, and limitations are my own.
