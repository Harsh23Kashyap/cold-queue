"""Cross-check local browser gap arithmetic on authored examples only."""
from pathlib import Path
import json,subprocess,random
r=random.Random(20261216);cases=[[0],[1,2,3,4],[10,60,2,2,90,3,3,40]]+[[r.randrange(0,1000000001) for _ in range(n)] for n in range(1,201)];texts=[','.join(map(str,x)) for x in cases]
script="import {rotateGaps} from './site/gaps.js';const input=JSON.parse((await import('node:fs')).readFileSync(0,'utf8'));console.log(JSON.stringify(input.map(rotateGaps)));"
out=json.loads(subprocess.check_output(['node','--input-type=module','-e',script],input=json.dumps(texts),text=True))
for gaps,got in zip(cases,out,strict=True):
 k=len(gaps)//2;rotated=gaps[k:]+gaps[:k];a=[0];b=[0]
 for x in gaps:a.append(a[-1]+x)
 for x in rotated:b.append(b[-1]+x)
 assert got['gaps']==list(map(str,gaps)) and got['rotated']==list(map(str,rotated));assert got['rotation_left']==k and got['requests']==len(gaps)+1;assert got['total_ns']==str(sum(gaps));assert got['original_arrivals']==list(map(str,a)) and got['rotated_arrivals']==list(map(str,b))
invalid=['','-1','1.2','Infinity','1000000001',','.join(['0']*201),'one,2']
script="import {rotateGaps} from './site/gaps.js';for(const x of JSON.parse((await import('node:fs')).readFileSync(0,'utf8'))){let rejected=false;try{rotateGaps(x)}catch{rejected=true}if(!rejected)throw Error(x)}console.log('invalid rejected');"
subprocess.run(['node','--input-type=module','-e',script],input=json.dumps(invalid),text=True,check=True)
receipt={'passed':True,'authored_cases':len(cases),'invalid_cases_rejected':len(invalid),'all_values_exact_integer_checked':True,'source_trace_execution':False};Path('qa/gap-lab-check.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
