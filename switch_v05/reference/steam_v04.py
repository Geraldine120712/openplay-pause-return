"""Steam pause-return pilot; observational coverage is inferred, not verified polling."""
from pathlib import Path
import json, sys, hashlib, argparse, warnings
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import brier_score_loss, log_loss, roc_auc_score
from sklearn.exceptions import ConvergenceWarning
import sklearn

ROOT=Path(__file__).resolve().parent;OUT=ROOT/'outputs'
DAY=86400*10**9;HOUR=3600*10**9
TS=lambda s:pd.Timestamp(s,tz='UTC')
CUTOFF=TS('2025-10-01')
A=['focal_minutes28','focal_days28','focal_hours28','focal_minutes90','focal_days90',
   'focal_recent7_days','focal_active_trend','last_update_minutes','focal_seen_days',
   'monitoring_days','covered_history90_days']
B=['gap_median','gap_q90','gap_cv','gap_share_ge7','seven_day_percentile','rhythm_missing']
C=['other_minutes_pause','other_days_pause','other_any_pause','other_minutes28','other_days28']
D=['other_titles_pause','other_top_share','other_hhi','other_first_observed_share']
BLOCKS={'A':A,'B':A+B,'C':A+B+C,'D':A+B+C+D,'A_activity':A+C}
LOG=set(['focal_minutes28','focal_days28','focal_hours28','focal_minutes90','focal_days90',
 'last_update_minutes','focal_seen_days','monitoring_days','covered_history90_days','gap_median','gap_q90','gap_cv',
 'other_minutes_pause','other_minutes28','other_titles_pause'])

def metrics(y,p,w=None):
    return {'brier':brier_score_loss(y,p,sample_weight=w),'log_loss':log_loss(y,p,labels=[0,1],sample_weight=w),
            'auc':roc_auc_score(y,p,sample_weight=w) if len(np.unique(y))>1 else np.nan,
            'observed_rate':np.average(y,weights=w),'predicted_rate':np.average(p,weights=w)}

def bootstrap(z,comparisons,n=1000):
    codes,ids=pd.factorize(z.pid);counts=np.bincount(codes);g=len(ids)
    rng=np.random.default_rng(20261124);draw=rng.integers(0,g,(n,g));rows=[]
    for new,old in comparisons:
        diff=(z.returned-z['p_'+new])**2-(z.returned-z['p_'+old])**2
        sums=np.bincount(codes,weights=diff,minlength=g);means=sums/counts
        for w in ['event','player']:
            vals=sums[draw].sum(1)/counts[draw].sum(1) if w=='event' else means[draw].mean(1)
            rows.append({'comparison':new+' minus '+old,'weighting':w,'delta_brier':diff.mean() if w=='event' else means.mean(),
                'ci_low':np.quantile(vals,.025),'ci_high':np.quantile(vals,.975),'players':g,'repeats':n})
    return pd.DataFrame(rows)

def estimator(cols,c):
    num=Pipeline([('impute',SimpleImputer(strategy='median',keep_empty_features=True)),('scale',StandardScaler())])
    pre=ColumnTransformer([('num',num,cols),('game',OneHotEncoder(handle_unknown='infrequent_if_exist',min_frequency=20),['appid'])])
    return Pipeline([('pre',pre),('model',LogisticRegression(C=c,max_iter=3000,random_state=20261124))])

def build_intervals(raw,vis,cutoff=CUTOFF):
    # Same-time private/unlinked events win over positive evidence.
    v=vis[['pid','timestamp','event']].copy()
    v['code']=v.event.map({'accountLinked':0,'steamDataPublic':1,'steamDataPrivate':2,'accountUnlinked':3})
    r=raw[['pid','timestamp']].drop_duplicates().assign(code=1)
    timeline=pd.concat([v[['pid','timestamp','code']],r],ignore_index=True)
    timeline=timeline[timeline.timestamp<cutoff].dropna().drop_duplicates().sort_values(['pid','timestamp','code'])
    intervals=[]
    for pid,g in timeline.groupby('pid',sort=False):
        linked=False;public=False;begin=None
        for t,c in zip(g.timestamp,g.code):
            before=linked and public
            if c==0:linked=True
            elif c==1:
                if linked:public=True
            elif c==2:public=False
            elif c==3:linked=False;public=False
            after=linked and public
            if after and not before:begin=t
            if before and not after:
                if t>begin:intervals.append((pid,begin,t))
                begin=None
        if linked and public and cutoff>begin:intervals.append((pid,begin,cutoff))
    q=pd.DataFrame(intervals,columns=['pid','coverage_start','coverage_end'])
    q['block_id']=np.arange(len(q))
    return q

def assign_blocks(d,intervals):
    result=np.full(len(d),-1,dtype=int)
    groups={pid:g for pid,g in intervals.groupby('pid',sort=False)}
    for pid,idx in d.groupby('pid',sort=False).groups.items():
        if pid not in groups:continue
        g=groups[pid];starts=g.coverage_start.astype('int64').to_numpy();ends=g.coverage_end.astype('int64').to_numpy()
        t=d.loc[idx,'timestamp'].astype('int64').to_numpy()
        j=np.searchsorted(starts,t,side='left')-1 # exclude first raw observation at opening
        valid=(j>=0)&(t<ends[np.maximum(j,0)])
        result[np.array(idx)[valid]]=g.block_id.to_numpy()[j[valid]]
    return result

def stat(t,minutes,lo,hi,include_hi=True):
    # History (lo,hi]; pause (lo,hi). Minute increments are assigned to observation time.
    mask=(t>lo)&((t<=hi) if include_hi else (t<hi))
    tt=t[mask];mm=minutes[mask]
    days=len(np.unique((tt-lo-1)//DAY))
    return mask,float(mm.sum()),days

def extract_features(e,d,intervals,raw,survey):
    pg={pid:g.sort_values('timestamp') for pid,g in d.groupby('pid',sort=False)}
    bounds=intervals.set_index('block_id')
    last_raw=raw.groupby('pid').timestamp.max().to_dict();records=[]
    for k,(pid,ev) in enumerate(e.groupby('pid',sort=False)):
        allp=pg[pid];first=allp.groupby('appid').timestamp.min().astype('int64').to_dict()
        byblock={b:g for b,g in allp[allp.block_id>=0].groupby('block_id')}
        for z in ev.itertuples():
            q=byblock[z.block_id];t=q.timestamp.astype('int64').to_numpy();minutes=q.minutes.to_numpy();ids=q.appid.to_numpy()
            t0=z.timestamp.value;tc=t0+7*DAY;start=bounds.loc[z.block_id,'coverage_start'].value
            ft=t[ids==z.appid];fm=minutes[ids==z.appid]
            a28,mins28,days28=stat(ft,fm,t0-28*DAY,t0)
            a90,mins90,days90=stat(ft,fm,max(t0-90*DAY,start),t0)
            _,_,days7=stat(ft,fm,t0-7*DAY,t0)
            _,_,days21=stat(ft,fm,t0-28*DAY,t0-7*DAY)
            ot=t[ids!=z.appid];om=minutes[ids!=z.appid];oi=ids[ids!=z.appid]
            mask,omin,oday=stat(ot,om,t0,tc,False)
            _,oldmin,oldday=stat(ot,om,t0-28*DAY,t0)
            amounts={}
            for app,mi in zip(oi[mask],om[mask]):amounts[app]=amounts.get(app,0.)+mi
            shares=np.array(list(amounts.values()))/omin if omin else np.array([])
            dates=np.unique(ft[a90]//DAY);gaps=np.diff(dates)
            enough=(len(gaps)>=3)&(t0-start>=90*DAY)
            outcome=q[(q.timestamp>=z.confirmation)&(q.timestamp<z.window_end)]
            other=int((outcome.appid!=z.appid).any())
            records.append({'event_id':z.event_id,'pid':pid,'appid':z.appid,'game_name':z.game_name,
                'last_observation':z.timestamp,'confirmation':z.confirmation,'window_end':z.window_end,
                'coverage_start':bounds.loc[z.block_id,'coverage_start'],'coverage_end':bounds.loc[z.block_id,'coverage_end'],
                'returned':int(z.returned),'other_play_outcome':other,'survey_cohort':int(pid in survey),
                'future_bracketed':int(last_raw[pid]>=z.window_end),
                'focal_minutes28':mins28,'focal_days28':days28,'focal_hours28':len(np.unique(ft[a28]//HOUR)),
                'focal_minutes90':mins90,'focal_days90':days90,'focal_recent7_days':days7,
                'focal_active_trend':days7/7-days21/21,'last_update_minutes':z.minutes,
                'focal_seen_days':(t0-first[z.appid])/DAY,'monitoring_days':(t0-start)/DAY,
                'covered_history90_days':min(90.,(t0-start)/DAY),
                'gap_median':float(np.median(gaps)) if enough else np.nan,
                'gap_q90':float(np.quantile(gaps,.9)) if enough else np.nan,
                'gap_cv':float(np.std(gaps)/np.mean(gaps)) if enough else np.nan,
                'gap_share_ge7':float(np.mean(gaps>=7)) if enough else np.nan,
                'seven_day_percentile':float(np.mean(gaps<=7)) if enough else np.nan,
                'rhythm_missing':int(not enough),'rhythm_gap_count':len(gaps),
                'other_minutes_pause':omin,'other_days_pause':oday,'other_any_pause':int(omin>0),
                'other_minutes28':oldmin,'other_days28':oldday,'other_titles_pause':len(amounts),
                'other_top_share':float(shares.max()) if omin else 0.,'other_hhi':float((shares**2).sum()) if omin else 0.,
                'other_first_observed_share':sum(v for a,v in amounts.items() if first[a]>t0)/omin if omin else 0.})
        if k%300==0:print('Features',k+1,'players',len(records),'events',flush=True)
    return pd.DataFrame(records).sort_values('event_id').reset_index(drop=True)

def verify(d,raw,intervals,e,f):
    # Same timestamp conflict; no linkage -> no observation; raw success can reopen after private.
    b=TS('2025-01-01')
    v=pd.DataFrame([('x',b,'accountLinked'),('x',b+pd.Timedelta(hours=1),'steamDataPrivate'),
                    ('x',b+pd.Timedelta(hours=3),'accountUnlinked')],columns=['pid','timestamp','event'])
    r=pd.DataFrame([('x',b),('x',b+pd.Timedelta(hours=1)),('x',b+pd.Timedelta(hours=2)),
                    ('x',b+pd.Timedelta(hours=4)),('z',b)],columns=['pid','timestamp'])
    q=build_intervals(r,v,b+pd.Timedelta(days=1))
    assert len(q)==2 and q.iloc[0].coverage_end==b+pd.Timedelta(hours=1) and q.iloc[1].coverage_end==b+pd.Timedelta(hours=3)
    t=np.array([0,7*DAY,14*DAY]);mi=np.array([1.,2.,3.])
    assert stat(t,mi,0,7*DAY,False)[1]==0
    assert stat(t,mi,-DAY,0,True)[1]==1
    assert f.event_id.is_unique and (f.monitoring_days>=28).all()
    assert (f.coverage_end>=f.window_end).all()
    assert ((f.focal_days28>=1)&(f.focal_days28<=28)).all()
    assert f.other_days_pause.between(0,7).all()
    groups={pid:g for pid,g in d.groupby('pid')}
    for z in f.sample(min(100,len(f)),random_state=20261124).itertuples():
        g=groups[z.pid];target=g[g.appid==z.appid];t0=z.last_observation;tc=z.confirmation;end=z.window_end
        assert not ((target.timestamp>t0)&(target.timestamp<tc)).any()
        assert int(((target.timestamp>=tc)&(target.timestamp<end)).any())==z.returned
        o=g[(g.appid!=z.appid)&(g.timestamp>t0)&(g.timestamp<tc)]
        assert np.isclose(o.minutes.sum(),z.other_minutes_pause)
    return {'coverage_state_boundary':'passed','time_boundary':'passed','independent_clean_event_checks':100}

def run(source):
    OUT.mkdir(exist_ok=True,parents=True)
    man=json.loads((ROOT/'source_manifest.json').read_text())
    for entry in man['files']:
        path=source/Path(entry['path']).name
        assert hashlib.sha256(path.read_bytes()).hexdigest()==entry['sha256'],path
    raw=pd.read_csv(source/'telemetry_steam_raw.csv.gz',low_memory=False)
    raw['timestamp']=pd.to_datetime(raw.timestamp,utc=True)
    raw['appid']=raw.steam_id.astype(str)
    raw=raw.sort_values(['pid','appid','timestamp'])
    raw['delta']=raw.groupby(['pid','appid']).playtime_forever.diff()
    vis=pd.read_csv(source/'telemetry_steam_account_linking_raw.csv.gz')
    vis['timestamp']=pd.to_datetime(vis.timestamp,utc=True)
    d=pd.read_csv(source/'steam.csv.gz',low_memory=False)
    input_rows=len(d);input_players=d.pid.nunique()
    d['timestamp']=pd.to_datetime(d.timestamp,utc=True);d['appid']=d.steam_id.astype(str)
    metadata=pd.read_csv(source/'game_metadata.csv.gz',low_memory=False)
    metadata=metadata[(metadata.platform=='Steam')&metadata.steam_id.notna()].copy()
    metadata['appid']=metadata.steam_id.astype(int).astype(str)
    software_terms=['Utilities','Animation & Modeling','Design & Illustration','Video Production',
                    'Audio Production','Photo Editing','Software Training','Game Development','Web Publishing']
    software_mask=metadata.steam_genres.fillna('').map(lambda s:bool(set(s.split('; '))&set(software_terms)))
    software_ids=set(metadata.loc[software_mask,'appid'])|{'2003310','250820','353380','228980'}
    soft=d[d.appid.isin(software_ids)].groupby(['appid','title_id']).agg(rows=('pid','size'),players=('pid','nunique'),minutes=('minutes','sum')).reset_index()
    soft['reason']='software genre category or explicit known utility appid'
    soft.to_csv(OUT/'excluded_software.csv',index=False)
    removed_software_rows=int(d.appid.isin(software_ids).sum())
    d=d[~d.appid.isin(software_ids)].copy()
    test_ids=set(metadata.loc[metadata.steam_store_type=='demo','appid'])
    test_ids |= set(d.loc[d.title_id.str.contains(r'\bdemo\b|\bbeta\b|\bplaytest\b|\btest server\b|\btechnical test\b',case=False,na=False),'appid'])
    d=d[(d.timestamp<CUTOFF)&(d.minutes>0)]
    d=d.groupby(['pid','appid','timestamp'],as_index=False).agg(minutes=('minutes','sum'),game_name=('title_id','first'))
    d=d.sort_values(['pid','appid','timestamp']).reset_index(drop=True)
    intervals=build_intervals(raw,vis);intervals.to_csv(OUT/'inferred_coverage_intervals.csv.gz',index=False)
    d['block_id']=assign_blocks(d,intervals)
    d['next_time']=d.groupby(['pid','appid']).timestamp.shift(-1)
    d['confirmation']=d.timestamp+pd.Timedelta(days=7);d['window_end']=d.timestamp+pd.Timedelta(days=14)
    gaps=d.next_time.isna()|(d.next_time>=d.confirmation)
    e=d[gaps].copy();flow={'candidate_pause_events':len(e)}
    flow['right_censored_global']=int((e.window_end>CUTOFF).sum());e=e[e.window_end<=CUTOFF]
    e=e.merge(intervals[['block_id','coverage_start','coverage_end']],on='block_id',how='left')
    valid=e.coverage_start.notna()&(e.coverage_start<=e.timestamp-pd.Timedelta(days=28))&(e.coverage_end>=e.window_end)
    flow['excluded_coverage_or_history28']=int((~valid).sum());e=e[valid].copy()
    # Do not interpret upstream-filtered positive focal changes as inactivity.
    cleankeys=pd.MultiIndex.from_frame(d[['pid','appid','timestamp']])
    positive=raw[raw.delta>0].copy()
    bad=positive[~pd.MultiIndex.from_frame(positive[['pid','appid','timestamp']]).isin(cleankeys)]
    badgroups={(pid,app):g.timestamp.astype('int64').to_numpy() for (pid,app),g in bad.groupby(['pid','appid'])}
    resetpairs=set(map(tuple,raw.loc[raw.delta<0,['pid','appid']].drop_duplicates().to_numpy()))
    quality=[]
    for z in e.itertuples():
        times=badgroups.get((z.pid,z.appid),np.array([],dtype='int64'))
        clean=not ((times>z.timestamp.value)&(times<z.window_end.value)).any()
        quality.append(clean and (z.pid,z.appid) not in resetpairs)
    flow['excluded_filtered_focal_increments_or_resets']=int(len(e)-sum(quality));e=e[np.array(quality)].copy()
    e['returned']=e.next_time.notna()&(e.next_time<e.window_end)
    e=e.sort_values(['confirmation','pid','appid']).reset_index(drop=True);e['event_id']=np.arange(len(e))
    e.to_csv(OUT/'events.csv.gz',index=False)
    survey=set(pd.read_csv(source/'survey_daily.csv.gz',usecols=['pid']).pid)|set(pd.read_csv(source/'survey_biweekly.csv.gz',usecols=['pid']).pid)
    print('Event flow',flow,'eligible',len(e),'players',e.pid.nunique(),flush=True)
    f=extract_features(e,d,intervals,raw,survey)
    f['demo_or_test']=f.appid.isin(test_ids).astype(int)
    checks=verify(d,raw,intervals,e,f)
    train=f.window_end<=TS('2025-06-01')
    val=(f.confirmation>=TS('2025-06-01'))&(f.window_end<=TS('2025-08-01'))
    refit=f.window_end<=TS('2025-08-01');test=f.confirmation>=TS('2025-08-01')
    assert not (refit&test).any()
    assert f.loc[refit,'window_end'].max()<=f.loc[test,'confirmation'].min()
    f['split']=np.select([train,val,test],['train','validation','test'],default='boundary_excluded')
    f.to_csv(OUT/'features.csv.gz',index=False)
    split=[]
    for name,mask in [('train',train),('validation',val),('refit',refit),('test',test)]:
        z=f[mask];split.append({'split':name,'events':len(z),'players':z.pid.nunique(),'games':z.appid.nunique(),
            'return_rate':z.returned.mean(),'first_confirmation':str(z.confirmation.min()),'last_confirmation':str(z.confirmation.max())})
    pd.DataFrame(split).to_csv(OUT/'split_counts.csv',index=False)
    print('Splits',split,flush=True)
    x=f.copy()
    for c in LOG:x[c]=np.log1p(x[c])
    y=f.returned;pred=f[test].copy()
    pred['seen_player']=pred.pid.isin(f.loc[refit,'pid']);pred['seen_game']=pred.appid.isin(f.loc[refit,'appid'])
    pred['p_constant']=y[refit].mean()
    tuning=[];chosen={};coefs=[]
    for name,cols in BLOCKS.items():
        scores=[]
        for c in [.1,1.,10.]:
            model=estimator(cols,c);model.fit(x[train],y[train]);p=model.predict_proba(x[val])[:,1]
            score=metrics(y[val],p);scores.append((score['brier'],c));tuning.append({'model':name,'C':c,**score})
        chosen[name]=min(scores)[1];model=estimator(cols,chosen[name]);model.fit(x[refit],y[refit])
        pred['p_'+name]=model.predict_proba(x[test])[:,1]
        coefs.extend({'model':name,'feature':n,'coefficient':v} for n,v in zip(model.named_steps['pre'].get_feature_names_out(),model.named_steps['model'].coef_[0]))
        print('Model',name,'C',chosen[name],metrics(y[test],pred['p_'+name]),flush=True)
    pred.to_csv(OUT/'test_predictions.csv.gz',index=False)
    pd.DataFrame(tuning).to_csv(OUT/'validation_tuning.csv',index=False)
    pd.DataFrame(coefs).to_csv(OUT/'coefficients_descriptive.csv',index=False)
    sub={'all':np.ones(len(pred),bool),'survey_cohort':pred.survey_cohort==1,
        'coverage_at_least90':pred.monitoring_days>=90,'focal_days28_at_least4':pred.focal_days28>=4,
        'rhythm_available':pred.rhythm_missing==0,'rhythm_missing':pred.rhythm_missing==1,
        'future_bracketed':pred.future_bracketed==1,'seen_game':pred.seen_game,'unseen_game':~pred.seen_game,
        'exclude_demo_test':pred.demo_or_test==0,
        'seen_player':pred.seen_player,'unseen_player':~pred.seen_player}
    rows=[];ci=[]
    for group,mask in sub.items():
        z=pred[mask]
        if not len(z):continue
        for name in ['constant']+list(BLOCKS):
            for w in ['event','player']:
                weight=None if w=='event' else 1/z.groupby('pid').pid.transform('size')
                rows.append({'group':group,'model':name,'weighting':w,'events':len(z),'players':z.pid.nunique(),**metrics(z.returned,z['p_'+name],weight)})
        if group in ['all','survey_cohort','coverage_at_least90','focal_days28_at_least4','rhythm_available','rhythm_missing','future_bracketed','exclude_demo_test']:
            q=bootstrap(z,[('B','A'),('C','B'),('D','C'),('D','A'),('A_activity','A'),('C','A_activity')])
            q['group']=group;ci.append(q)
    pd.DataFrame(rows).to_csv(OUT/'metrics.csv',index=False)
    pd.concat(ci).to_csv(OUT/'paired_brier_bootstrap.csv',index=False)
    calibration=[]
    for name in ['A','B','C','D']:
        z=pred.assign(bin=pd.cut(pred['p_'+name],np.linspace(0,1,11),include_lowest=True))
        for b,g in z.groupby('bin',observed=True):
            calibration.append({'model':name,'bin':str(b),'n':len(g),'predicted':g['p_'+name].mean(),'observed':g.returned.mean()})
    pd.DataFrame(calibration).to_csv(OUT/'calibration.csv',index=False)
    quad=[]
    for cohort,z in [('all',f),('test',pred)]:
        for a in [0,1]:
            for b in [0,1]:
                hit=(z.returned==a)&(z.other_play_outcome==b)
                quad.append({'cohort':cohort,'returned':a,'other':b,'events':int(hit.sum()),'event_share':hit.mean(),
                            'player_equal_share':z.assign(hit=hit).groupby('pid').hit.mean().mean()})
    pd.DataFrame(quad).to_csv(OUT/'four_destinations.csv',index=False)
    bygame=f.groupby('appid').agg(game_name=('game_name','last'),events=('returned','size'),players=('pid','nunique'),returns=('returned','sum'),
        rhythm_estimable=('rhythm_missing',lambda z:int((z==0).sum())))
    tg=pred.groupby('appid').agg(test_events=('returned','size'),test_players=('pid','nunique'))
    bygame.join(tg,on='appid').reset_index().sort_values('events',ascending=False).to_csv(OUT/'game_sample_counts.csv',index=False)
    report={'platform':'Steam','commit':man['commit'],'cutoff':str(CUTOFF),'input_rows':input_rows,'input_players':input_players,
        'raw_players':raw.pid.nunique(),'coverage_intervals':len(intervals),'clean_records_outside_inferred_intervals':int((d.block_id<0).sum()),
        'excluded_software_rows':removed_software_rows,'excluded_software_titles':len(soft),'demo_test_events':int(f.demo_or_test.sum()),
        **flow,'eligible_events':len(f),'eligible_players':f.pid.nunique(),'games':f.appid.nunique(),'returns':int(f.returned.sum()),
        'rhythm_missing':int(f.rhythm_missing.sum()),'coverage_under90':int((f.monitoring_days<90).sum()),
        'survey_players':f.loc[f.survey_cohort==1,'pid'].nunique(),'chosen_C':chosen,'checks':checks,
        'python':sys.version.split()[0],'pandas':pd.__version__,'numpy':np.__version__,'sklearn':sklearn.__version__}
    (OUT/'run_metadata.json').write_text(json.dumps(report,indent=2))
    print(json.dumps(report,indent=2),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--source',type=Path,default=ROOT/'data');args=p.parse_args()
    with warnings.catch_warnings():
        warnings.simplefilter('error',ConvergenceWarning)
        run(args.source)
