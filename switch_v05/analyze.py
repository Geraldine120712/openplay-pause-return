"""Frozen v05 audit and Switch transport validation. See PROTOCOL.md."""
from pathlib import Path
import sys,json,hashlib,datetime,gzip
import numpy as np
import pandas as pd
sys.path.insert(0,str(Path(__file__).parent/'reference'))
import steam_v04 as base
ROOT=Path(__file__).resolve().parent;OUT=ROOT/'outputs';OUT.mkdir(exist_ok=True)
DAY=base.DAY;HOUR=base.HOUR;START=base.TS('2022-05-01').value;END=base.CUTOFF.value

def iso(v):return pd.Timestamp(v,tz='UTC')
def union_intervals(a):
    a=sorted(a);out=[]
    for s,e in a:
        if not out or s>out[-1][1]:out.append([int(s),int(e)])
        else:out[-1][1]=max(out[-1][1],int(e))
    return out

def occupied(a,b,width,origin=0):
    return len(set(k for s,e in zip(a,b) for k in range(int((s-origin)//width),int((e-1-origin)//width)+1)))
def stats(s,e,lo,hi):
    mask=(s<hi)&(e>lo);a=np.maximum(s[mask],lo);b=np.minimum(e[mask],hi)
    return mask,float((b-a).sum()/6e10),occupied(a,b,DAY,lo),occupied(a,b,HOUR)
def profile(s,e,lo,hi):
    mask=(s<hi)&(e>lo);a=np.maximum(s[mask],lo);b=np.minimum(e[mask],hi);v=np.zeros(42)
    # UTC epoch Thursday origin; cyclic shift does not change similarity.
    for x,y in zip(a,b):
        while x<y:
            k=x//(4*HOUR);end=min(y,(k+1)*4*HOUR);v[int(k%42)]+=(end-x)/6e10;x=end
    return v

def similarity(a,b):
    if a.sum()==0 or b.sum()==0:return np.nan,np.nan
    return float(a@b/np.sqrt((a@a)*(b@b))),float(np.minimum(a/a.sum(),b/b.sum()).sum())

def prop_rows(z,label):
    rows=[];rng=np.random.default_rng(20261201)
    for name,q in [('all',z)]+[(str(k),g) for k,g in z.groupby('destination')]:
        if len(q)==0:continue
        counts=q.groupby('pid').size().to_numpy();sums=q.groupby('pid').switch_positive.sum().to_numpy();means=sums/counts
        draws=rng.integers(0,len(counts),(1000,len(counts)))
        for w in ['event','player']:
            vals=sums[draws].sum(1)/counts[draws].sum(1) if w=='event' else means[draws].mean(1)
            rows.append({'cohort':label,'destination':name,'weighting':w,'events':len(q),'players':q.pid.nunique(),
              'positive_events':int(q.switch_positive.sum()),'rate':float(sums.sum()/counts.sum() if w=='event' else means.mean()),
              'ci_low':np.quantile(vals,.025),'ci_high':np.quantile(vals,.975),'positive_ge5min':int((q.switch_minutes>=5).sum())})
    return rows

def nonoverlap(q):
    selected=[]
    for _,g in q.sort_values(['confirmation','event_id']).groupby('pid',sort=False):
        end=-1
        for z in g.itertuples():
            if z.confirmation>=end:selected.append(z.Index);end=z.window_end
    return q.loc[selected]

manifest=json.loads((ROOT/'source_manifest.json').read_text())
assert hashlib.sha256((ROOT/'PROTOCOL.md').read_bytes()).hexdigest()==manifest['protocol_sha256_before_model_run']
for ent in manifest['inputs']:
    payload=(ROOT/'data'/ent['name']).read_bytes()
    # Generated gzip headers contain run-specific metadata; verify CSV content.
    if ent['name']=='steam_v04_features.csv.gz':
        payload=gzip.decompress(payload); expected=ent['content_sha256']
    else:expected=ent['sha256']
    assert hashlib.sha256(payload).hexdigest()==expected,ent['name']
intake=pd.read_csv(ROOT/'data/survey_intake.csv.gz',low_memory=False).set_index('pid')
raw=pd.read_csv(ROOT/'data/telemetry_nintendo_raw.csv.gz',low_memory=False)
for c in ['session_start','session_end','time_of_pull']:raw[c]=pd.to_datetime(raw[c],utc=True).astype('int64')
creation=pd.to_datetime(intake.nintendo_account_creation_date,utc=True,errors='coerce')
coverage=raw.groupby('pid').time_of_pull.max().to_frame('end')
coverage['start']=creation.reindex(coverage.index).astype('int64').clip(lower=START)
coverage['end']=coverage.end.clip(upper=END)
coverage['intake_date']=pd.to_datetime(intake.date,utc=True).astype('int64').reindex(coverage.index)
coverage.to_csv(OUT/'account_coverage.csv')
n=pd.read_csv(ROOT/'data/nintendo.csv.gz')
for c in ['session_start','session_end']:n[c]=pd.to_datetime(n[c],utc=True).astype('int64')
checks={};checks['input_rows']=len(n);checks['input_players']=n.pid.nunique();checks['input_games']=n.title_id.nunique()
checks['invalid_clean_endpoints']=int((n.session_end<=n.session_start).sum())
checks['clean_duration_error_max']=float(np.max(abs((n.session_end-n.session_start)/6e10-n.duration)))
checks['clean_sessions_before_account_creation']=int((n.session_start<n.pid.map(creation.astype('int64'))).sum())
checks['clean_sessions_after_analysis_cutoff']=int((n.session_end>n.pid.map(coverage.end)).sum())
checks['clean_sessions_after_actual_pull']=int((n.session_end>n.pid.map(raw.groupby('pid').time_of_pull.max())).sum())
merged=[]
for (pid,title),g in n.groupby(['pid','title_id'],sort=False):
    for s,e in union_intervals(zip(g.session_start,g.session_end)):merged.append((pid,title,s,e))
n=pd.DataFrame(merged,columns=['pid','appid','start','end'])
checks['merged_sessions']=len(n)
ng={pid:g for pid,g in n.groupby('pid',sort=False)}
fg={(pid,app):g.sort_values('start') for (pid,app),g in n.groupby(['pid','appid'],sort=False)}
# Audit: use union of all recorded Nintendo sessions to avoid overlapping duration inflation.
allunions={pid:np.array(union_intervals(zip(g.start,g.end)),dtype='int64') for pid,g in ng.items()}
sf=pd.read_csv(ROOT/'data/steam_v04_features.csv.gz')
for c in ['last_observation','confirmation','window_end']:sf[c]=pd.to_datetime(sf[c],utc=True).astype('int64')
audit=sf[sf.pid.isin(coverage.index)].copy()
audit['coverage_start']=audit.pid.map(coverage.start);audit['coverage_end']=audit.pid.map(coverage.end)
audit['intake_date']=audit.pid.map(coverage.intake_date)
first=n.groupby('pid').start.min();last=n.groupby('pid').end.max()
audit['first_switch']=audit.pid.map(first);audit['last_switch']=audit.pid.map(last)
audit['destination']=np.select([audit.returned.eq(1)&audit.other_play_outcome.eq(1),audit.returned.eq(1),audit.other_play_outcome.eq(1)],['both','focal_only','other_only'],default='quiet')
mins=[]
for z in audit.itertuples():
    q=allunions.get(z.pid,np.empty((0,2),dtype='int64'))
    mins.append(float(np.maximum(0,np.minimum(q[:,1],z.window_end)-np.maximum(q[:,0],z.confirmation)).sum()/6e10))
audit['switch_minutes']=mins;audit['switch_positive']=audit.switch_minutes>0
cohorts={'ever_clean_no_future_activity_requirement':audit[audit.first_switch.notna()],
 'provider_coverage':audit[(audit.coverage_start<=audit.confirmation)&(audit.coverage_end>=audit.window_end)],
 'future_activity_bracket':audit[(audit.first_switch<=audit.confirmation)&(audit.last_switch>=audit.window_end)]}
primary=cohorts['provider_coverage']
cohorts['provider_coverage_prior_switch_activity']=primary[primary.first_switch<primary.confirmation]
cohorts['provider_coverage_intake_before_confirmation']=primary[primary.intake_date<=primary.confirmation]
cohorts['provider_nonoverlapping_all_windows']=nonoverlap(primary)
cohorts['provider_nonoverlapping_quiet_windows']=nonoverlap(primary[primary.destination=='quiet'])
summary=[]
for label,q in cohorts.items():summary.extend(prop_rows(q,label))
pd.DataFrame(summary).to_csv(OUT/'crossplatform_summary.csv',index=False)
audit.to_csv(OUT/'crossplatform_event_audit.csv.gz',index=False)
quiet=primary[primary.destination=='quiet'];unions=[]
for pid,g in quiet.groupby('pid'):
    q=allunions.get(pid,np.empty((0,2),dtype='int64'));intervals=union_intervals(zip(g.confirmation,g.window_end));positive=0;minutes=0
    for s,e in intervals:
        m=np.maximum(0,np.minimum(q[:,1],e)-np.maximum(q[:,0],s)).sum()/6e10;minutes+=m;positive+=int(m>0)
    unions.append({'pid':pid,'original_events':len(g),'merged_intervals':len(intervals),'positive_intervals':positive,'positive_any':int(positive>0),'switch_minutes':minutes})
u=pd.DataFrame(unions);u.to_csv(OUT/'quiet_interval_union.csv',index=False)
checks['crossplatform_primary']={'events':len(primary),'players':primary.pid.nunique(),'quiet_events':len(quiet),'quiet_players':quiet.pid.nunique(),'quiet_positive':int(quiet.switch_positive.sum()),'quiet_unique_positive_players':int(u.positive_any.sum())}
print('CROSS PLATFORM',checks['crossplatform_primary'],flush=True)
# Raw activities dropped or not fully represented in clean; merge duplicates across pulls.
r=raw[(raw.duration>=1)&(raw.session_start<raw.session_end)&(raw.session_end<=raw.time_of_pull)&(raw.session_start<END)]
r=r.drop_duplicates(['pid','title_id','session_start','session_end'])
missing={};bad_count=0
for key,g in r.groupby(['pid','title_id'],sort=False):
    clean=fg.get(key);s=g.session_start.to_numpy();e=g.session_end.to_numpy()
    if clean is None:ok=np.zeros(len(g),dtype=bool)
    else:
        cs=clean.start.to_numpy();ce=clean.end.to_numpy();j=np.searchsorted(cs,s,side='right')-1
        ok=(j>=0)&(ce[np.maximum(j,0)]>=e)
    if (~ok).any():missing[key]=np.array(union_intervals(zip(s[~ok],e[~ok])),dtype='int64');bad_count+=int((~ok).sum())
checks['raw_valid_unique_sessions']=len(r);checks['raw_not_contained_clean']=bad_count
# Candidate creation without inspecting outcome distributions for cohort/threshold decisions.
flow={'candidate_pauses':0,'excluded_followup':0,'excluded_history28':0,'excluded_raw_focal_activity':0}
records=[]
for (pid,app),g in fg.items():
    s=g.start.to_numpy();e=g.end.to_numpy();cov=coverage.loc[pid];nxt=np.r_[s[1:],np.iinfo(np.int64).max]
    for j in np.flatnonzero(nxt-e>=7*DAY):
        t0=e[j];tc=t0+7*DAY;end=tc+7*DAY;flow['candidate_pauses']+=1
        if end>cov.end:flow['excluded_followup']+=1;continue
        if t0-28*DAY<cov.start:flow['excluded_history28']+=1;continue
        bad=missing.get((pid,app),np.empty((0,2),dtype='int64'))
        if ((bad[:,0]<end)&(bad[:,1]>t0)).any():flow['excluded_raw_focal_activity']+=1;continue
        records.append({'pid':pid,'appid':app,'t0':t0,'confirmation':tc,'window_end':end,'coverage_start':int(cov.start),'coverage_end':int(cov.end),
            'returned':int(nxt[j]<end),'next_start':int(nxt[j]) if nxt[j]<np.iinfo(np.int64).max else -1,
            'last_session_minutes':float((e[j]-s[j])/6e10),'history_filtered':int(((bad[:,0]<t0)&(bad[:,1]>t0-28*DAY)).any())})
ev=pd.DataFrame(records).sort_values(['confirmation','pid','appid']).reset_index(drop=True);ev['event_id']=np.arange(len(ev));ev.to_csv(OUT/'events.csv.gz',index=False)
print('EVENTS',flow,'eligible',len(ev),'players',ev.pid.nunique(),flush=True)
# Interval-based features; all predictions are made at confirmation.
features=[];persistence=[]
for idx,(pid,events) in enumerate(ev.groupby('pid',sort=False)):
    allq=ng[pid];s=allq.start.to_numpy();en=allq.end.to_numpy();apps=allq.appid.to_numpy()
    firsts=allq.groupby('appid').start.min().to_dict()
    for z in events.itertuples():
        t0=z.t0;tc=z.confirmation;start=z.coverage_start;fm=apps==z.appid;fs=s[fm];fe=en[fm]
        a28,m28,d28,h28=stats(fs,fe,t0-28*DAY,t0);a90,m90,d90,_=stats(fs,fe,max(t0-90*DAY,start),t0)
        _,_,d7,_=stats(fs,fe,t0-7*DAY,t0);_,_,d21,_=stats(fs,fe,t0-28*DAY,t0-7*DAY)
        os=s[~fm];oe=en[~fm];oa=apps[~fm];op,om,od,_=stats(os,oe,t0,tc);_,om28,od28,_=stats(os,oe,t0-28*DAY,t0)
        vals=np.maximum(0,np.minimum(oe,tc)-np.maximum(os,t0))/6e10;amounts={}
        for app,v in zip(oa[op],vals[op]):amounts[app]=amounts.get(app,0)+v
        shares=np.array(list(amounts.values()))/om if om else np.array([])
        aa=np.maximum(fs[a90],max(t0-90*DAY,start));bb=np.minimum(fe[a90],t0)
        dates=np.unique([k for a,b in zip(aa,bb) for k in range(int(a//DAY),int((b-1)//DAY)+1)]);gaps=np.diff(dates)
        enough=t0-start>=90*DAY and len(gaps)>=3
        _,_,_,allhours=stats(s,en,t0-28*DAY,t0);_,allmin,alldays,_=stats(s,en,t0-28*DAY,t0)
        left=profile(s,en,t0-28*DAY,t0-14*DAY);right=profile(s,en,t0-14*DAY,t0)
        sim,overlap=similarity(left,right);align,_=similarity(profile(os,oe,t0-28*DAY,t0-14*DAY),profile(fs,fe,t0-14*DAY,t0))
        weeks=sum(int(((s<t0-k*7*DAY)&(en>t0-(k+1)*7*DAY)).any()) for k in range(4))
        other=int(((os<z.window_end)&(oe>tc)).any())
        row={**z._asdict(),'other_play_outcome':other,'focal_minutes28':m28,'focal_days28':d28,'focal_hours28':h28,
             'focal_minutes90':m90,'focal_days90':d90,'focal_recent7_days':d7,'focal_active_trend':d7/7-d21/21,
             'last_update_minutes':z.last_session_minutes,'focal_seen_days':(t0-firsts[z.appid])/DAY,
             'monitoring_days':(t0-start)/DAY,'covered_history90_days':min(90,(t0-start)/DAY),
             'gap_median':np.median(gaps) if enough else np.nan,'gap_q90':np.quantile(gaps,.9) if enough else np.nan,
             'gap_cv':np.std(gaps)/np.mean(gaps) if enough else np.nan,'gap_share_ge7':np.mean(gaps>=7) if enough else np.nan,
             'seven_day_percentile':np.mean(gaps<=7) if enough else np.nan,'rhythm_missing':int(not enough),
             'other_minutes_pause':om,'other_days_pause':od,'other_any_pause':int(om>0),'other_minutes28':om28,'other_days28':od28,
             'other_titles_pause':len(amounts),'other_top_share':shares.max() if om else 0,'other_hhi':(shares**2).sum() if om else 0,
             'other_first_observed_share':sum(v for a,v in amounts.items() if firsts[a]>t0)/om if om else 0,
             'all_minutes28':allmin,'all_days28':alldays,'all_hours28':allhours,'all_active_weeks28':weeks,
             'weekly_profile_similarity':sim,'weekly_profile_overlap':overlap,'focal_other_time_alignment':align,
             'weekly_profile_missing':int(np.isnan(sim)),'alignment_missing':int(np.isnan(align))}
        row.pop('Index',None);features.append(row)
        if z.returned:
            end=z.next_start+14*DAY;eligible=end<=z.coverage_end
            bad=missing.get((pid,z.appid),np.empty((0,2),dtype='int64'))
            contaminated=bool(((bad[:,0]<end)&(bad[:,1]>z.next_start)).any())
            _,mi,days,_=stats(fs,fe,z.next_start,end) if eligible else (None,np.nan,np.nan,None)
            persistence.append({'event_id':z.event_id,'pid':pid,'eligible_followup14':eligible,'filtered_raw_followup':contaminated,
                'active_days14':days if eligible and not contaminated else np.nan,'minutes14':mi if eligible and not contaminated else np.nan,
                'prior_active_days28':d28,'weekly_frequency_ratio':2*days/d28 if eligible and not contaminated else np.nan})
    if idx%250==0:print('FEATURES',idx,len(features),flush=True)
f=pd.DataFrame(features).sort_values('event_id').reset_index(drop=True)
tr=f.window_end<=base.TS('2024-01-01').value;va=(f.confirmation>=base.TS('2024-01-01').value)&(f.window_end<=base.TS('2025-01-01').value)
refit=f.window_end<=base.TS('2025-01-01').value;te=f.confirmation>=base.TS('2025-01-01').value
f['split']=np.select([tr,va,te],['train','validation','test'],default='boundary')
f.to_csv(OUT/'features.csv.gz',index=False);pd.DataFrame(persistence).to_csv(OUT/'return_persistence.csv.gz',index=False)
assert not (refit&te).any();assert f.loc[refit,'window_end'].max()<=f.loc[te,'confirmation'].min()
# Meaningful boundary and independently recalculated label checks.
assert union_intervals([(0,2),(1,3),(3,4),(7,9)])==[[0,4],[7,9]]
assert stats(np.array([0]),np.array([HOUR]),HOUR,2*HOUR)[1]==0
assert stats(np.array([0]),np.array([2*HOUR]),HOUR,2*HOUR)[1]==60
assert occupied(np.array([0]),np.array([DAY]),DAY)==1
assert occupied(np.array([DAY-1]),np.array([DAY+1]),DAY)==2
for z in f.sample(min(100,len(f)),random_state=20261201).itertuples():
    q=fg[z.pid,z.appid]
    assert not ((q.start<z.confirmation)&(q.end>z.t0)).any()
    assert int(((q.start<z.window_end)&(q.end>z.confirmation)).any())==z.returned
assert f.focal_days28.between(1,28).all();assert f.other_days_pause.between(0,7).all()
checks['synthetic_interval_and_day_boundaries']='passed';checks['independent_label_checks']=100
checks['flow']=flow;checks['eligible_events']=len(f);checks['eligible_players']=f.pid.nunique();checks['eligible_games']=f.appid.nunique()
splits=[]
for name,mask in [('train',tr),('validation',va),('refit',refit),('test',te)]:
    q=f[mask];splits.append({'split':name,'events':len(q),'players':q.pid.nunique(),'games':q.appid.nunique(),'return_rate':q.returned.mean(),
         'rhythm_available':int((q.rhythm_missing==0).sum()),'weekly_profile_available':int((q.weekly_profile_missing==0).sum()),'alignment_available':int((q.alignment_missing==0).sum())})
pd.DataFrame(splits).to_csv(OUT/'split_counts.csv',index=False)
print('SPLITS',splits,flush=True)
# No more protocol changes after this point.
checks['fit_started_at_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat();checks['protocol_sha256']=manifest['protocol_sha256_before_model_run']
(OUT/'pre_fit_checks.json').write_text(json.dumps(checks,indent=2,default=str))
T=['all_minutes28','all_days28','all_hours28','all_active_weeks28']
R=['weekly_profile_similarity','weekly_profile_overlap','focal_other_time_alignment','weekly_profile_missing','alignment_missing']
blocks={'A':base.A,'AB':base.A+base.B,'AC':base.A+base.C,'ABCD':base.A+base.B+base.C+base.D,'ACD':base.A+base.C+base.D,
 'ACDT':base.A+base.C+base.D+T,'ACDTR':base.A+base.C+base.D+T+R}
x=f.copy()
for c in base.LOG|set(T):x[c]=np.log1p(x[c])
y=f.returned;pred=f.loc[te].copy();pred['p_constant']=y[refit].mean();tuning=[];chosen={};coefs=[]
for name,cols in blocks.items():
    scores=[]
    for c in [.1,1.,10.]:
        model=base.estimator(cols,c);model.fit(x[tr],y[tr]);p=model.predict_proba(x[va])[:,1]
        met=base.metrics(y[va],p);scores.append((met['brier'],c));tuning.append({'model':name,'C':c,**met})
    chosen[name]=min(scores)[1];model=base.estimator(cols,chosen[name]);model.fit(x[refit],y[refit])
    pred['p_'+name]=model.predict_proba(x[te])[:,1]
    coefs.extend({'model':name,'feature':k,'coefficient':v} for k,v in zip(model.named_steps['pre'].get_feature_names_out(),model.named_steps['model'].coef_[0]))
    print('MODEL',name,'C',chosen[name],base.metrics(pred.returned,pred['p_'+name]),flush=True)
pred.to_csv(OUT/'test_predictions.csv.gz',index=False);pd.DataFrame(tuning).to_csv(OUT/'validation_tuning.csv',index=False)
pd.DataFrame(coefs).to_csv(OUT/'coefficients_descriptive.csv',index=False)
comparisons=[('AB','A'),('ACD','A'),('ABCD','A'),('ACDTR','ACDT'),('ACD','AC')]
boot=base.bootstrap(pred,comparisons);boot.to_csv(OUT/'paired_brier_bootstrap.csv',index=False)
# Relative gain intervals use paired cluster draws and a resampled denominator.
codes,ids=pd.factorize(pred.pid);counts=np.bincount(codes);rng=np.random.default_rng(20261201);draw=rng.integers(0,len(ids),(1000,len(ids)));rel=[]
for new,old in comparisons:
    losses={k:np.bincount(codes,weights=(pred.returned-pred['p_'+k])**2) for k in [new,old]}
    for w in ['event','player']:
        oldv=losses[old] if w=='event' else losses[old]/counts;newv=losses[new] if w=='event' else losses[new]/counts
        dist=(oldv[draw].sum(1)-newv[draw].sum(1))/oldv[draw].sum(1)
        low,high=np.quantile(dist,[.025,.975]);rel.append({'comparison':new+' minus '+old,'weighting':w,
         'relative_gain':(oldv.sum()-newv.sum())/oldv.sum(),'ci_low':low,'ci_high':high,
         'threshold':.01,'interpretation':'gain_at_least_1pct_supported' if low>.01 else ('gain_at_least_1pct_excluded_under_interval_assumptions' if high<.01 else 'inconclusive_at_1pct')})
pd.DataFrame(rel).to_csv(OUT/'relative_gain_threshold.csv',index=False)
metrics=[];cal=[];quarter=[]
w=1/pred.groupby('pid').pid.transform('size')
for name in ['constant']+list(blocks):
    for label,weights in [('event',None),('player',w)]:metrics.append({'model':name,'weighting':label,**base.metrics(pred.returned,pred['p_'+name],weights)})
    z=pred[['returned','p_'+name]].copy();z['bin']=pd.cut(z['p_'+name],np.linspace(0,1,11),include_lowest=True)
    for bn,g in z.groupby('bin',observed=True):cal.append({'model':name,'bin':str(bn),'n':len(g),'predicted':g['p_'+name].mean(),'observed':g.returned.mean()})
for q,g in pred.groupby(pd.to_datetime(pred.confirmation,utc=True).dt.quarter):
    ww=1/g.groupby('pid').pid.transform('size')
    for new,old in comparisons:
        diff=(g.returned-g['p_'+new])**2-(g.returned-g['p_'+old])**2
        for wname,weight in [('event',None),('player',ww)]:quarter.append({'quarter':int(q),'comparison':new+' minus '+old,'weighting':wname,'events':len(g),'players':g.pid.nunique(),'delta_brier':np.average(diff,weights=weight)})
pd.DataFrame(metrics).to_csv(OUT/'metrics.csv',index=False);pd.DataFrame(cal).to_csv(OUT/'calibration.csv',index=False);pd.DataFrame(quarter).to_csv(OUT/'quarterly_deltas.csv',index=False)
checks['chosen_C']=chosen;checks['fit_finished_at_utc']=datetime.datetime.now(datetime.timezone.utc).isoformat()
(OUT/'run_metadata.json').write_text(json.dumps(checks,indent=2,default=str))
print('COMPLETE',flush=True)
