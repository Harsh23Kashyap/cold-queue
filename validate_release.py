"""Check all saved records/provenance and retain both incomplete primaries."""
import json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parent
read=lambda n:json.loads((R/n).read_text())
for n,h in read('SCIENCE_SEALS.json')['files'].items():assert hashlib.sha256((R/n).read_bytes()).hexdigest()==h,n
e=read('site/evidence.json');original=read('qa/first-cloud/original-analysis.json');combined=read('qa/combined-followup-analysis.json');assert e['primary_state']==original['primary_state']=='incomplete_no_survivor_average';assert e['followup_primary_state']==combined['primary_state']=='incomplete_no_survivor_average';seen=set();jobs=0
for p in e['profiles']:
 i=int(p['id'][2:]);assert i not in seen;seen.add(i);root='qa/unrun-followup' if i in [7,8] else 'qa/first-cloud';l=read(root+'/ledger-only/'+p['id']+'/ledger.json');assert p['jobs']==l['jobs'] and p['input_archives']==l['input_archives'];assert p['original_summary']==next(x for x in original['profiles'] if x['profile']==p['id']);assert p['combined_summary']==next(x for x in combined['profiles'] if x['profile']==p['id']);assert p['artifact']==next(x for x in read(root+'/artifact-receipts.json') if x['name'].endswith(p['id']));assert p['run']==(49717755500 if i in [7,8] else 49699129001);jobs+=len(p['jobs'])
assert len(seen)==10 and jobs==120;alljobs=[j for p in e['profiles'] for j in p['jobs']];assert sum(j['metrics']['missing'] for j in alljobs)==e['missing_latency_rows']==164;assert sum(j['metrics']['source_completion_eligible'] for j in alljobs)==e['source_flag_jobs']==120
assert sum(p['original_summary']['primary_eligible'] for p in e['profiles'])==e['original_eligible_profiles']==5;assert sum(p['combined_summary']['primary_eligible'] for p in e['profiles'])==e['combined_eligible_profiles']==7
assert json.loads((R/'site/integrity.js').read_text().removeprefix('export const evidenceHash=').strip().removesuffix(';'))==hashlib.sha256((R/'site/evidence.json').read_bytes()).hexdigest()
print(json.dumps({'passed':True,'science_seals':30,'profiles':10,'saved_jobs':120,'missing_rows':164,'both_incomplete_primaries_and_provenance_preserved':True}))
