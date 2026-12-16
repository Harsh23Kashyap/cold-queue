"""Aggregate all ten saved profile ledgers; never replace a missing primary cohort."""
from pathlib import Path
from decimal import Decimal
import json
import numpy as np
R=Path(__file__).resolve().parent

def benefit(lz4,zstd):
    baseline=Decimal(lz4)
    if baseline<=0:raise ValueError('Nonpositive baseline mean')
    return (baseline-Decimal(zstd))/baseline*100

def analyze(evidence):
    profiles=[];all_jobs=[]
    for i in range(10):
        profile=f'tr{i}';path=Path(evidence)/profile/'ledger.json'
        if not path.exists():profiles.append({'profile':profile,'primary_eligible':False,'reason':'Missing profile ledger'});continue
        ledger=json.loads(path.read_text());jobs=ledger['jobs'];all_jobs+=jobs
        primary={}
        for codec,block in [('lz4',4096),('zstd',2048)]:
            for timing in ['original','rotated']:
                name=f'{profile}-{codec}-{block}-{timing}'
                matches=[j for j in jobs if j['id']==name]
                if len(matches)==1 and matches[0]['state']=='terminal_zero' and matches[0].get('metrics',{}).get('full_primary_eligible'):
                    primary[f'{codec}-{timing}']=matches[0]['metrics']['mean_latency_ns']
        eligible=len(primary)==4
        row={'profile':profile,'primary_eligible':eligible,'observed_terminal_jobs':len(jobs),'profile_state':ledger['state']}
        if eligible:
            before=benefit(primary['lz4-original'],primary['zstd-original']);after=benefit(primary['lz4-rotated'],primary['zstd-rotated'])
            row.update(original_benefit_percent=str(before),rotated_benefit_percent=str(after),change_percentage_points=str(after-before))
        else:row['reason']='At least one of four required full-completion jobs is missing, failed or incomplete'
        profiles.append(row)
    complete=all(p['primary_eligible'] for p in profiles)
    result={'scope':'Ten released synthetic profiles; not original private fleet or hardware','primary_state':'complete' if complete else 'incomplete_no_survivor_average','profiles':profiles,'saved_job_records':len(all_jobs),'expected_jobs':120,'secondary_all_jobs':all_jobs}
    if complete:
        values=np.array([float(p['change_percentage_points']) for p in profiles]);rng=np.random.default_rng(834715)
        means=values[rng.integers(0,10,size=(10000,10))].mean(axis=1)
        result['primary_summary']={'mean_change_pp':float(values.mean()),'median_change_pp':float(np.median(values)),'min_pp':float(values.min()),'max_pp':float(values.max()),'bootstrap_95_percentile_pp':np.quantile(means,[.025,.975]).tolist(),'bootstrap_replicates':10000,'bootstrap_seed':834715,'inference_limit':'Conditional on ten fixed released profiles and one generation each; no population certification'}
    return result

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('evidence');parser.add_argument('output');args=parser.parse_args()
    path=Path(args.output)
    if path.exists():raise FileExistsError('Never overwrite first saved analysis')
    path.write_text(json.dumps(analyze(args.evidence),indent=2)+'\n')
