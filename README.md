# Do players come back after a 7-day break?

**Predicting return after a break, and checking for "invisible" breaks, using public play records from Steam and Nintendo Switch**

One-page version of the results: **https://geraldine120712.github.io/openplay-pause-return/**

![Overview figure](docs/figures/overview.png)

## In short

Whether a player who has not touched a game for 7 days comes back in the next 7 days is largely decided by **how they have been playing that game recently**. Adding personal play rhythm, activity in other games, or day-of-week × time-of-day regularity improved prediction by **less than 1%**. This held on both Steam and Switch, two platforms that record play in completely different ways.

At the same time, **disappearing from one platform does not mean quitting games**. In about one in six weeks with no Steam activity at all, the same player was playing on Switch.

## Question and data

- **Question**: at the moment a player has gone 7 days without playing a game, predict whether they return to that game in the next 7 days. Does information beyond that game's own history (personal rhythm, activity in other games, etc.) improve the prediction?
- **Data**: [Open Play](https://github.com/digital-wellbeing/open-play), a research project at the University of Oxford. Real play records shared with participants' consent. Pinned to commit `7e55b04`.
  - **Steam**: 2,545 players, 36,429 seven-day breaks. Test period Aug–Sep 2025: 1,995 players, 15,065 breaks.
  - **Switch**: 1,613 players, 36,785 breaks. Test period 2025: 1,301 players, 10,684 breaks. Records cover Nintendo-published or Nintendo-distributed titles only.

## Main findings

**1. Most of the predictive signal comes from recent play of that game**

Compared with a baseline that gives everyone the same probability, a model using only that game's history improved the Brier score (error of probability forecasts) by 9.1% on Steam and 7.0% on Switch. The same 7-day break means very different things for different players. In the Steam test period, players who had played the game on just 1 of the previous 28 days returned 10.7% of the time; those who had played on 8 or more days returned 37.0% of the time.

**2. Adding other information gains less than 1%**

| Added information | Gain (relative Brier improvement) | 95% interval |
| --- | --- | --- |
| Steam: personal rhythm + activity in other games | +0.36% | −0.02% to +0.73% |
| Switch: personal rhythm + activity in other games | +0.20% | −0.11% to +0.54% |
| Switch: day-of-week × time-of-day regularity | −0.03% | −0.09% to +0.03% |

All upper bounds are below 1%. On Switch, longer histories meant personal rhythm could be computed for 46% of training cases (6% on Steam), and it still added nothing. So rhythm did not fail on Steam because it could not be computed; it carried no information beyond recent play of the game.

**3. Silence on one platform is not necessarily churn**

Among 655 players with records on both platforms, there were 1,386 seven-day windows (477 players) with no Steam activity at all. In 16.6% of them (95% interval 13.5–20.2%), the player played on Switch during the same 7 days. Switch records cover Nintendo titles only, so the true share of play elsewhere is probably higher. This is not a "switching rate", though.

**4. Coming back is not the same as recovering**

Of 7,232 returns within 7 days on Switch, 38.5% played on only 1 day in the following 14 days, and 42.3% played on 3 or more days.

## Business implications

| Finding | Supports | Does not support | What to test next |
| --- | --- | --- | --- |
| Most predictive signal comes from that game's history | Little need to build a cross-title, cross-platform data pipeline just for return prediction. A simple segmentation (recent days played) is enough to operate on | "Who should get a notification?" Players likely to return may return without one | An experiment that randomizes notifications within each segment |
| Silence on one platform is not necessarily churn | Define churn per person, not per platform. Expect single-platform churn rates to be inflated | "They switched to Switch" | Re-estimate churn where the same person can be identified across platforms |
| Coming back is not the same as recovering | Evaluate win-back measures by "played on 3+ days within 14 days", not "logged in" | "The measure restored the habit" | Compare the conclusions of the two metrics within an experiment |

The ratio of post-break to pre-break play frequency is not used as a recovery metric, because players who had played on only 1 day mechanically look as if they "recovered".

## Method highlights

- **Separate "no record" from "not playing"**: Steam records are the times at which a change in cumulative playtime was observed; nothing is recorded while a profile is private. From account linking and visibility status I reconstructed the periods that were plausibly observable, and kept only cases where the whole span from 28 days before the break to the end of the outcome window fell inside one.
- **Predict at the decision point**: the prediction time is the moment "7 days without play" is confirmed, and only information available before then is used.
- **Add information one block at a time, on the same cases**: that game's history → + personal rhythm → + activity volume in other games → + its composition.
- **Split by time**: train on the past, evaluate once on a later period.
- **Honest uncertainty**: take the per-case difference in error between two models, and resample by player to get intervals (multiple breaks by the same player are not independent).
- **A threshold for a meaningful difference**: 1% relative Brier improvement, checking whether the upper bound falls below it (this threshold is an exploratory convention).

## Limitations

- **The results are exploratory.** The Steam test period had been looked at before, and the Switch quality-check rule (sub-1-minute launches do not count as activity) was aligned with the upstream definition after a first look at the results. The pre-revision results are kept in `switch_v05/outputs_strict_any_positive/`; the conclusion is the same.
- Switch records cover Nintendo titles only, not all games.
- The cross-platform comparison involves overlapping participants; it is not a replication in an independent sample.
- Participants chose to share their records for research and may not represent players in general.
- These are predictive results and do not show causal effects (e.g. that a notification would bring players back).

## Repository layout

```
steam_v04/      Steam analysis (code, protocol, results, aggregate outputs)
switch_v05/     Switch replication and cross-platform check (same)
  reference/    protocol and code from before the quality-check revision
scripts/        data download, full run, overview figure
docs/           one-page version of the results (GitHub Pages)
```

Each folder's README.md describes its files and lists the model names. The analysis protocols were written before any model was fitted, in Chinese (`PROTOCOL.md`); they are kept unchanged as the record, with English translations in `PROTOCOL_en.md`. The Switch `analyze.py` checks the SHA-256 of the original before running.

## Reproducing

The original analysis ran on Python 3.12 with the versions pinned in requirements.txt. It takes a few minutes to a quarter of an hour on CPU.

```bash
python -m pip install -r steam_v04/requirements.txt
bash scripts/run_all.sh
```

**Use the versions in requirements.txt.** pandas 3.x changed the internal datetime unit from nanoseconds to microseconds, which breaks the day arithmetic in the analysis code (`run_all.sh` checks the version first and stops). Installing into a virtual environment (`python -m venv .venv`) is recommended.

`run_all.sh` runs, in order: data download (verified by SHA-256) → Steam analysis → Switch analysis → overview figure. The cross-platform check on the Switch side takes the case table produced by the Steam side as input.

## Data and ethics

The data are not included in this repository. Open Play data are released under CC0 with **a clause prohibiting re-identification of participants** ([DATA_LICENSE_OpenPlay.txt](DATA_LICENSE_OpenPlay.txt)). For that reason, intermediate outputs containing player IDs or per-case timestamps are not published either; only aggregate results are. Rerunning the pipeline regenerates the intermediate outputs locally.

## Use of generative AI

Generative AI (ChatGPT, Claude) was used for implementing, reviewing, and documenting the code. The research question, analysis decisions, interpretation of results, and limitations are my own.
