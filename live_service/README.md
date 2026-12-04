# Live-service silence: by subtype and title

The middle stage of the project, kept as a record. It followed the game-type follow-up and came before the re-engagement main line ([`../reengagement/`](../reengagement/)).

**The question.** Once a player has been silent for *d* days, what is the chance that they come back to the game within the next 30? How does this differ between kinds of live-service game and between specific titles?

Results: [RESULTS.md](RESULTS.md). How this stage was revised after review: [../REVISIONS.md](../REVISIONS.md).

## Definitions

| Term | Meaning |
|---|---|
| Break | No play of a title for 7 days after its last play `t0` (Steam: last increase in cumulative playtime; Switch: last session) |
| Time to return | Days from `t0` to the next play of the same title, censored at the end of the account's observed coverage |
| *c<sub>d</sub>* | P(back within the next 30 days \| silent *d* days) = 1 − S(*d* + 30) / S(*d*), with S from a Kaplan–Meier estimate. Reported only while at least 30 breaks are still observed at *d* + 30 |
| Heavy players | 4+ active days in the 28 days before the break; tiers 4–7, 8–13, 14+ |
| Subtypes | **Steam:** priority rules on each title's six most-voted store tags, plus hand labels for untagged titles and a reviewed list of fixes. **Switch:** hand labels. All in `outputs/B_title_subtype_labels.csv` |
| Estimands (titles) | **each break**: standardized to the platform's mix of prior-activity tiers. **each player equal**: 1 / breaks per player, with no other weighting. **first break**: each player's first heavy break in the window, standardized |
| Intervals | Percentile intervals over 200–300 player resamples. An interval is shown only if at least 95% of resamples give a value |

## Files

| File | Contents |
|---|---|
| `analyze.py` | Everything below, from the break tables of `steam_v04` / `switch_v05` and the raw play records (a few minutes) |
| `outputs/B_title_subtype_labels.csv` | Platform, title, class, subtype and number of breaks for every title |
| `outputs/C_switch_long_return.csv` | Switch: share returned by day 14, 90, 180 and 365, and late return given none by day 14, by class and prior activity |
| `outputs/C_pokemon_sv_long_gap_returns_by_week.csv` | Pokémon Scarlet/Violet: weekly returns after 30+ days of silence, with DLC release weeks marked |
| `outputs/D_subtype_silence_boundary.csv` | By subtype and activity: *c*<sub>14</sub>, *c*<sub>30</sub>, the first day *c* falls below 50%, breaks and players still at risk |
| `outputs/E_subtype_boundary_reweighted.csv` | The same for heavy players, reweighted to a common prior-activity mix |
| `outputs/F_title_return_curves_summary.csv` | Titles with 150+ heavy breaks: *c*<sub>14</sub>…*c*<sub>90</sub> under the three estimands, players at risk |
| `outputs/F_rank_agreement_first_break.csv` | Rank agreement of title *c*<sub>14</sub> between estimands, with the number of titles that have both |
| `outputs/F_title_curves_points.csv` | Full curves *c*<sub>d</sub> per title |
| `outputs/G_titles_vs_peers.csv` | Each title (100+ heavy breaks) minus its peers (same platform and subtype) at 14 and 30 days of silence |
| `../docs/figures/live_*.png` | Figures (long-horizon return, subtypes, titles, Switch curves, titles vs peers) |

## Not here any more

Recovery after a return, broken down by length of silence, moved to [`../reengagement/`](../reengagement/). That version uses fixed horizons and the same activity measure before and after the break.
