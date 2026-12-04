"""Report final Steam outputs, without fitting or selecting any new models."""
from pathlib import Path
import json,html,base64
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT=Path(__file__).resolve().parent;OUT=ROOT/'outputs'
meta=json.loads((OUT/'run_metadata.json').read_text())
m=pd.read_csv(OUT/'metrics.csv');ci=pd.read_csv(OUT/'paired_brier_bootstrap.csv')
f=pd.read_csv(OUT/'features.csv.gz');p=pd.read_csv(OUT/'test_predictions.csv.gz')
splits=pd.read_csv(OUT/'split_counts.csv');cal=pd.read_csv(OUT/'calibration.csv')
g=pd.read_csv(OUT/'game_sample_counts.csv');soft=pd.read_csv(OUT/'excluded_software.csv')
q=pd.read_csv(OUT/'four_destinations.csv')
labels={'constant':'Constant baseline (same probability for everyone)','A':'A: focal-game history','B':'B: + personal rhythm',
        'C':'C: + activity volume in other games','D':'D: + activity composition','A_activity':'A + activity volume (no rhythm)'}
event=m[(m.group=='all')&(m.weighting=='event')].set_index('model')
player=m[(m.group=='all')&(m.weighting=='player')].set_index('model')
delta=ci[(ci.group=='all')&(ci.weighting=='event')&(ci.comparison=='D minus A')].iloc[0]
delta_p=ci[(ci.group=='all')&(ci.weighting=='player')&(ci.comparison=='D minus A')].iloc[0]
conclusion=('The overall improvement from the added information is not stable' if delta.ci_low<=0<=delta.ci_high
            else 'The added information improved performance in this test' if delta.ci_high<0
            else 'The added information worsened performance in this test')

plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False})
fig,axes=plt.subplots(1,3,figsize=(16,4.8),layout='constrained')
ax=axes[0]
comp=['B minus A','C minus B','D minus C','D minus A']
for j,w in enumerate(['event','player']):
    z=ci[(ci.group=='all')&(ci.weighting==w)].set_index('comparison').loc[comp]
    ax.errorbar(z.delta_brier,np.arange(4)+(j-.5)*.17,
        xerr=np.vstack([z.delta_brier-z.ci_low,z.ci_high-z.delta_brier]),fmt='o',capsize=3,
        label=w+' weighted',color=['#287994','#b67435'][j])
ax.axvline(0,color='#83909b',ls='--',lw=1);ax.set_yticks(range(4),['+ rhythm (B - A)','+ other activity (C - B)','+ composition (D - C)','All additions (D - A)'])
ax.invert_yaxis();ax.set_xlabel('Change in Brier score (lower is better)')
ax.ticklabel_format(axis='x',style='sci',scilimits=(-3,-3))
ax.legend(frameon=False,fontsize=8,loc='upper center',bbox_to_anchor=(.5,-.18),ncol=2)
ax.set_title('Incremental predictive information',loc='left',weight='bold')
ax=axes[1];ax.plot([0,1],[0,1],'--',color='#83909b')
for name,color in [('A','#69728d'),('D','#287994')]:
    z=cal[(cal.model==name)&(cal.n>=20)]
    ax.plot(z.predicted,z.observed,'o-',color=color,label='Model '+name)
ax.set(xlim=(0,.8),ylim=(0,.8),xlabel='Predicted probability',ylabel='Observed return rate')
ax.set_title('Test-set calibration',loc='left',weight='bold');ax.legend(frameon=False)
ax.text(.02,.75,'Bins with at least 20 events',fontsize=8,color='#6c7882')
ax=axes[2]
cats=pd.cut(p.focal_days28,[0,1,3,7,28],labels=['1 day','2-3 days','4-7 days','8-28 days'])
z=p.groupby(cats,observed=True).returned.agg(['mean','size'])
z.to_csv(OUT/'history_strata_test.csv')
ax.bar(z.index.astype(str),z['mean']*100,color=['#b6c9d1','#82a9b7','#4f90a5','#287994'])
for i,row in enumerate(z.itertuples()):
    ax.text(i,row.mean*100+1,f'{row.mean:.1%}\nn={row.size:,}',ha='center',fontsize=9)
ax.set_ylim(0,max(55,z['mean'].max()*100+12))
ax.set_ylabel('Observed return (%)');ax.set_xlabel('Focal active days in the 28d before pause')
ax.set_title('Different histories, different return rates',loc='left',weight='bold')
fig.suptitle(f'Steam | August-September 2025 holdout | {len(p):,} events / {p.pid.nunique():,} players',fontsize=14,weight='bold')
fig.savefig(OUT/'steam_first_results.png',dpi=160);plt.close(fig)

def mdtable(df):
    lines=['| '+' | '.join(map(str,df.columns))+' |','| '+' | '.join(['---']*len(df.columns))+' |']
    return '\n'.join(lines+['| '+' | '.join(map(str,row))+' |' for row in df.itertuples(index=False,name=None)])

main=event.reset_index()[['model','brier','auc','log_loss']]
main['model']=main.model.map(labels)
for c in ['brier','auc','log_loss']:main[c]=main[c].map(lambda x:f'{x:.5f}')
main.columns=['Model','Brier ↓','ROC-AUC ↑','Log loss ↓']
comp_names={'B minus A':'B − A','C minus B':'C − B','D minus C':'D − C','D minus A':'D − A',
            'A_activity minus A':'(A + volume) − A','C minus A_activity':'C − (A + volume)'}
cf=ci[ci.group=='all'].copy()
cf['interval']=cf.apply(lambda r:f'[{r.ci_low:.6f}, {r.ci_high:.6f}]'.replace('-','−'),axis=1)
cf['delta_brier']=cf.delta_brier.map(lambda x:f'{x:.6f}'.replace('-','−'))
cf['comparison']=cf.comparison.map(comp_names)
cf['weighting']=cf.weighting.map({'event':'per break','player':'per player'})
cf=cf[['comparison','weighting','delta_brier','interval']]
cf.columns=['Comparison (new − old)','Weighting','Brier change','95% interval']
flow=pd.DataFrame([
 ['Candidate 7-day breaks',meta['candidate_pause_events']],
 ['Excluded: overall follow-up not finished',meta['right_censored_global']],
 ['Excluded: inferred observation period or previous 28 days insufficient',meta['excluded_coverage_or_history28']],
 ['Excluded: focal increment removed upstream, or cumulative value went backwards',meta['excluded_filtered_focal_increments_or_resets']],
 ['Final breaks',meta['eligible_events']],['Final players',meta['eligible_players']]],columns=['Step','Count'])
flow['Count']=flow.Count.map(lambda x:f'{x:,}')
split=splits[['split','events','players','games','return_rate']].copy()
split['split']=split.split.map(lambda x:{'train':'Train','validation':'Validation','refit':'Refit','test':'Test'}.get(x,x))
for c in ['events','players','games']:split[c]=split[c].map(lambda x:f'{x:,}')
split['return_rate']=split.return_rate.map(lambda x:f'{x:.2%}')
split.columns=['Period','Breaks','Players','Titles','Return rate']
quad=q[q.cohort=='all'].copy()
quad['destination']=['No game activity observed on Steam','Other titles only','Back to the focal game only','Focal game and other titles']
quad['events']=quad.events.map(lambda x:f'{x:,}')
quad['event_share']=quad.event_share.map(lambda x:f'{x:.2%}')
quad['player_equal_share']=quad.player_equal_share.map(lambda x:f'{x:.2%}')
quad=quad[['destination','events','event_share','player_equal_share']]
quad.columns=['Destination in the 7 days after the break','Breaks','Share of breaks','Share per player']
targets=[646570,1102190,2742830,2379780,1811990,2179850]
games=g[g.appid.isin(targets)].copy()
games=games.set_index('appid').reindex(targets).reset_index()
for c in ['events','players','returns','test_events','test_players']:games[c]=games[c].fillna(0).astype(int)
games=games[['game_name','players','events','returns','test_players','test_events']]
games.columns=['Title','Eligible players','Breaks','Returns','Test players','Test breaks']
games.to_csv(OUT/'selected_game_counts.csv',index=False)
group_names={'all':'All','survey_cohort':'Survey sub-sample','coverage_at_least90':'Current inferred observation period ≥ 90 days',
 'focal_days28_at_least4':'Focal game active in ≥ 4 bins of 28 days','rhythm_available':'Rhythm computable','rhythm_missing':'Rhythm history insufficient',
 'future_bracketed':'Later records bracket the window (selective)','exclude_demo_test':'Excluding demo/test focal games (post hoc)',
 'seen_game':'Titles seen in training','unseen_game':'Titles not seen in training','seen_player':'Players seen in training','unseen_player':'Players not seen in training'}
sub=m[(m.weighting=='event')&(m.model.isin(['A','D']))].pivot(index='group',columns='model',values='brier')
sub=sub.join(m[(m.weighting=='event')&(m.model=='A')].set_index('group')[['events','players','observed_rate']])
sub['D−A']=sub.D-sub.A;sub=sub.reset_index()
sub=sub.set_index('group').loc[['all']+sorted(x for x in sub.group if x!='all')].reset_index()
sub['group']=sub.group.map(group_names)
sub=sub[['group','events','players','observed_rate','A','D','D−A']]
for c in ['A','D','D−A']:sub[c]=sub[c].map(lambda x:f'{x:.6f}'.replace('-','−'))
for c in ['events','players']:sub[c]=sub[c].map(lambda x:f'{int(x):,}')
sub['observed_rate']=sub.observed_rate.map(lambda x:f'{x:.2%}')
sub.columns=['Subgroup','Breaks','Players','Return rate','Brier A','Brier D','D − A']
notes={'main':'Lower Brier is better; it is the error of probability forecasts, not accuracy. AUC is not a hit rate either.',
       'cf':'A negative Brier change means the new model is better.',
       'sub':'Absolute Brier scores should not be compared directly across subgroups (their return rates differ).'}
tables=[('Sample flow',flow,None),('Time split',split,None),('Test results for the main models',main,notes['main']),
        ('Paired differences and uncertainty',cf,notes['cf']),('Four destinations, all periods',quad,None),
        ('Test subgroups',sub,notes['sub']),('Usable sample sizes for candidate titles',games,None)]

def n(x):return f'{x:,}'
summary=f"""The upstream clean table contains {n(meta['input_players'])} players. After game cleaning, inferred observation periods, and the 28-day history and 14-day follow-up requirements, {n(meta['eligible_players'])} players, {n(meta['eligible_events'])} breaks and {n(meta['games'])} appids remain. Compared with the earlier Xbox exploration (304 players, 21,473 breaks), that is {meta['eligible_players']/304:.2f}× the players and {meta['eligible_events']/21473:.2f}× the cases. The two are neither the same population nor a strict platform comparison.

The final test period is Aug–Sep 2025: {n(len(p))} breaks, {n(p.pid.nunique())} players, observed return rate {p.returned.mean():.2%}. The focal-history model A has a Brier score of {event.loc['A','brier']:.5f} and the full model D {event.loc['D','brier']:.5f}, so D − A = {delta.delta_brier:.6f} with a player-level bootstrap 95% interval of [{delta.ci_low:.6f}, {delta.ci_high:.6f}]. {conclusion}. With equal weight per player the change is {delta_p.delta_brier:.6f}, interval [{delta_p.ci_low:.6f}, {delta_p.ci_high:.6f}].

The larger sample makes the comparison more precise, but the current models show no stable, substantive gain from the added information. This does not mean time rhythm or cross-title activity has no value: only the pre-specified features and a regularized logistic regression were tested.""".replace('= -','= −').replace('[-','[−').replace(', -',', −').replace('is -','is −')

qc=f"""Steam's raw records are mainly changes in cumulative playtime, not a complete log of successful fetches. The main sample requires the whole 42 days (28 days before + 7-day break + 7-day outcome) to fall inside one inferred observation period. Known privacy changes or unlinking end a period. Without such negative events, though, the analysis relies on the assumption that the account stays observable; unrecorded outages, per-game hiding and offline reporting cannot be fully identified. No Steam record does not mean no play on any platform.

Data checks showed that the upstream clean table still contains software such as Wallpaper Engine and Blender, sometimes with steam_store_type = game. Based on software genres and obvious tool appids, {meta['excluded_software_titles']} appids and {n(meta['excluded_software_rows'])} rows were additionally excluded (list in outputs/excluded_software.csv). The rule is applied equally to the focal game and to other titles, so that software running in the background does not count as "playing other games".

The first model results were seen before the software cleaning. After cleaning, the same models and validation procedure were rerun. This is a transparently recorded data-quality fix, and the post-fix test period can only be read as an exploratory re-check. {n(meta['demo_test_events'])} breaks are on focal games flagged as demos or tests; results excluding them are a post hoc subgroup, not a refit, and demo activity is not fully removed from histories. The end of a time-limited test can produce low return rates, so title-level interpretation needs separate checks."""

rhythm=f"""{n(meta['rhythm_missing'])} of {n(meta['eligible_events'])} breaks ({meta['rhythm_missing']/meta['eligible_events']:.2%}) could not get a 90-day rhythm under the strict rule, which requires at least 90 days in the current inferred observation period and at least 3 completed gaps between active days. Of these, {n(meta['coverage_under90'])} had observation periods shorter than 90 days. Because Steam adds a continuous-coverage condition, this share is not directly comparable with "insufficient rhythm history" on Xbox.

So "B does not improve stably" is also constrained by how few cases have computable rhythm. A next stage should compare short-term rhythm representations with a sub-sample that has enough history, with models and validation rules fixed in advance. Missing cases are not treated as "just tried it", and cases are not trimmed to manufacture significance. Because the test period has been seen, all later changes are labeled exploratory.

Note: the later Switch check (`../switch_v05/`) could compute rhythm for 46% of training cases and still found no gain."""

methods="""t0 is defined by observation time, not by an inferred session end. Positive increments with the same player × appid × timestamp are summed. tc = t0 + 7 days; a break requires no positive focal increment in (t0, tc), and the return label is whether there is an increment in [tc, tc + 7 days). Window boundaries were checked on synthetic data.
All history features are available before tc. Future owned-games snapshots are not used. The count of active hours is not a session count, and minutes are the upstream-corrected values. Actual play times while offline cannot be pinned down.
The main analysis compares only nested information blocks on the same sample. Model A has focal history and appid; B adds history rhythm, C other activity volume, D composition. "A + volume" is an extra comparison to separate the blocks' contributions.
Training labels are those confirmed by June 1, validation covers June–July, and the final refit uses breaks whose labels were confirmed by August 1. The test period is August–September; labels that straddle a boundary do not leak into earlier training. Parameters were chosen by validation Brier only.
Models are trained with per-break weights and evaluated with both per-break and per-player weights. The bootstrap resamples players 1,000 times and reflects only variation across test players for the fitted model; it does not include refitting or variation over time.
For 100 breaks, the break, the return and other-title minutes were checked independently. For observation-period transitions, same-time positive/negative conflicts, records after unlinking, and re-publication boundaries were checked. Focal positive increments removed upstream within a break window, and player × title pairs whose cumulative value went backwards, were excluded.
This is a predictive analysis; it cannot estimate the effect of interventions such as recommending another game. appid encoding and regularization do not remove all differences between titles. Subgroups are not corrected for multiple comparisons."""

md='# Steam: predicting return after a 7-day break (results)\n\n'+summary+'\n\n## Data quality and coverage assumptions\n\n'+qc+'\n\n## Share of cases with computable rhythm\n\n'+rhythm
for title,table,note in tables:
    md+='\n\n## '+title+'\n\n'+mdtable(table)
    if note:md+='\n\n'+note
md+='\n\n## Methods and checks\n\n'+'\n'.join('- '+s for s in methods.splitlines())
md+='\n\nSource: https://github.com/digital-wellbeing/open-play/tree/'+meta['commit']+'\n\nSee [PROTOCOL_en.md](PROTOCOL_en.md) and [FEATURES.md](FEATURES.md) for definitions.\n'
(ROOT/'RESULTS.md').write_text(md)

def paras(t):return ''.join('<p>'+html.escape(s)+'</p>' for s in t.split('\n\n') if s)
img=base64.b64encode((OUT/'steam_first_results.png').read_bytes()).decode()
body='<h1>Steam: return after a 7-day break</h1><p class="sub">Open Play · pinned data version · results after software cleaning</p>'
body+='<div class="lead">'+f'{meta["eligible_players"]:,} players · {meta["eligible_events"]:,} breaks<br>'+conclusion+'</div>'+paras(summary)
body+='<img alt="Steam incremental information, calibration, and return rate by prior activity" src="data:image/png;base64,'+img+'">'
body+='<h2>Data quality and coverage assumptions</h2>'+paras(qc)+'<h2>Share of cases with computable rhythm</h2>'+paras(rhythm)
for title,table,note in tables:
    body+='<h2>'+title+'</h2><div class="table">'+table.to_html(index=False,border=0)+'</div>'
    if note:body+='<p class="sub">'+html.escape(note)+'</p>'
body+='<p class="sub">An interval that crosses zero does not prove there is no effect. Subgroup results are exploratory; the sample with later records bracketing the window is selective.</p>'
body+='<h2>Methods and checks</h2><ul>'+''.join('<li>'+html.escape(s)+'</li>' for s in methods.splitlines())+'</ul>'
body+='<p class="sub">Pinned data version: '+meta['commit']+'</p>'
css='body{font-family:system-ui,sans-serif;max-width:1180px;margin:40px auto;padding:0 26px;color:#233645;line-height:1.7;background:#f7fafc}h1{font-size:32px}h2{margin-top:38px;color:#23657f}p{max-width:1050px}.sub{color:#667783;font-size:14px}.lead{padding:22px;background:#e6f0f5;border-left:5px solid #287994;font-size:22px;font-weight:600}img{width:100%;margin:22px 0}table{border-collapse:collapse;width:100%;font-size:14px;background:white}td,th{padding:9px 12px;border-bottom:1px solid #dce6ec;text-align:right}td:first-child,th:first-child{text-align:left}th{background:#e9f0f5}.table{overflow:auto}li{margin:12px 0}'
(ROOT/'steam_report.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Steam: return after a 7-day break</title><style>'+css+'</style><body>'+body+'</body></html>')
print('Report complete',conclusion,flush=True)
