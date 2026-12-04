# Follow-up: where "recent play predicts return" breaks

Takes the 7-day breaks from the Steam study (`../steam_v04/`) and the Switch study (`../switch_v05/`), labels each game as open-ended (replayable) or story/campaign, and asks four questions:

1. Does recent play predict return equally well in both kinds of game, within the same title?
2. Does the share of prior play that fell in the last week go with return? (First framed as "burnout"; that reading is withdrawn, see RESULTS §2.)
3. After a return, does the player get back to their usual frequency? (Superseded by [`../reengagement/`](../reengagement/); the first-session claim is withdrawn.)
4. On Steam, does what someone plays during the break go with whether they return?

It also refits the prediction models of the main study without story games, to check that the "<1% gain" result does not depend on them.

Results: [RESULTS.md](RESULTS.md). Corrections after independent review: [../REVISIONS.md](../REVISIONS.md). This is exploratory and descriptive work: all periods are used, several cuts were tried, and nothing here was pre-registered.

## Files

| File | Contents |
| --- | --- |
| `analyze.py` | Everything below, from the break tables of the two studies and the raw play records |
| `outputs/title_type_labels.csv` | Type of every title, the rule that set it, Steam's top six store tags, and the number of breaks |
| `outputs/return_by_activity_and_type.csv` | Return rate by prior play days and type (the headline figure, `../docs/figures/return_by_type.png`) |
| `outputs/slope_by_type_within_title.csv` | Within-title logistic slopes of return on prior play days, by type |
| `outputs/saturation_rates.csv` / `saturation_odds.csv` | Return by the share of prior active days in the last week (low, middle, high), with and without adjusting for how new the player is |
| `outputs/recovery_by_type.csv` | Frequency after return relative to before, by type and prior activity (superseded; counts session-start days only) |
| `outputs/first_session_after_return.csv` / `first_session_summary.csv` | Switch: first session length after return and play in the following 14 days (original definition; its conclusion is withdrawn) |
| `outputs/steam_break_destinations.csv` | Steam: return rate by what was mostly played during the break |
| `outputs/prediction_by_type.csv` | Prediction gains of the main study's models, by type and refit without story games |

## Game types

- **Steam**: open-ended if any of a title's six most-voted store tags marks a replayable design (multiplayer, co-op, roguelike, sandbox, survival, simulation, strategy, sports, racing, card game, free to play and similar); otherwise story/campaign if a top tag marks story, RPG, adventure, platformer, puzzle, metroidvania or similar; otherwise "other". Titles without store tags fall back to a coarser rule on IGDB genres and modes. Demos and test builds are left out.
- **Switch**: hand labels for the 69 titles with the most breaks; the lists are at the top of `analyze.py`. Classic-console collections and utilities are "other".

These are rules, not an official taxonomy, and some titles are misclassified (for example Geometry Dash and Beat Saber are labelled story/campaign). The label file is there to check them.

## Running

`analyze.py` needs `../steam_v04/outputs/features.csv.gz` and `../switch_v05/outputs/features.csv.gz`, which the two studies write, plus the downloaded raw data. `../scripts/run_all.sh` runs it after the two studies. It reproduced every table here when run with scikit-learn 1.9 and pandas 3.0; unlike the main analysis code it does not depend on the pandas datetime unit, but it has not yet been run with the pinned versions in requirements.txt.
