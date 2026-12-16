"""Independently stream retained artifacts; never extract full trace archives."""
import gzip,hashlib,json,io,re
from pathlib import Path
from zipfile import ZipFile
from decimal import Decimal as D
from math import ceil
from collections import Counter
R=Path(__file__).resolve().parent/'unrun-followup'
def check(z,name,rec):
 h=hashlib.sha256();size=0
 with z.open(name) as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b);size+=len(b)
 assert h.hexdigest()==rec['gzip_sha256'] and size==rec['gzip_bytes'],name
 h=hashlib.sha256();size=0
 with z.open(name) as f,gzip.GzipFile(fileobj=f) as g:
  for line in g:h.update(line);size+=len(line);yield line.decode()
 assert h.hexdigest()==rec['raw_sha256'] and size==rec['raw_bytes'],name
reports=[]
for i in [7,8]:
 p=f'tr{i}'; ledger=json.loads((R/'ledger-only'/p/'ledger.json').read_text());z=ZipFile(R/f'cold-queue-unrun-followup-{p}.zip');jobs=0;archives=0;traceinfo={}
 for j in ledger['jobs']:
  records={x['file']:x for x in j.get('evidence_files',[])}; values=[];hits=0;controllers={};stdout=''
  for name,rec in records.items():
   lines=check(z,f"{p}/{j['id']}/{name}",rec);archives+=1
   for line in lines:
    if name=='latency_rows.txt.gz' and line.lstrip().startswith('0x'):
     f=line.split();assert len(f)==5;int(f[0],16);a,r,l=map(D,f[1:4]);assert all(x.is_finite() for x in (a,r,l));assert a>=0 and l>=0 and 0<=r<=100 and f[4] in ('0','1');values.append(l);hits+=int(f[4])
    elif name=='stats.txt.gz':
     m=re.match(r'^system\.shared_mem_ctrl_(\d+)\.dram\.bytesRead::total\s+(\d+)',line)
     if m:controllers[str(m[1])]=int(m[2])
    elif name=='stdout.txt.gz':stdout+=line
  if 'metrics' in j:
   m=j['metrics'];n=len(values);s=sum(values,D(0));v=sorted(values);assert n and n<=j['expected_requests'];assert set(controllers)=={'0','1','2','3'};memory=sum(controllers.values());assert memory>0
   expected={'completed':n,'requests':j['expected_requests'],'missing':j['expected_requests']-n,'hits':hits,'misses':n-hits,'zero_latency_rows':sum(x==0 for x in values),'controller_bytes':controllers,'memory_read_bytes':memory,'completion_marker':'because All CXL requests completed' in stdout,'max_tick_marker':'Artifact experiment max tick reached' in stdout or 'simulate() limit reached' in stdout}
   expected['full_primary_eligible']=expected['completion_marker'] and n==j['expected_requests'];expected['source_completion_eligible']=D(n)/j['expected_requests']>=D('.9999')
   for k,w in expected.items():assert m[k]==w,(j['id'],k,m[k],w)
   for k,w in {'completion_fraction':D(n)/j['expected_requests'],'latency_sum_ns':s,'mean_latency_ns':s/n,'p95_latency_ns':v[ceil(n*D('.95'))-1],'p99_latency_ns':v[ceil(n*D('.99'))-1],'bandwidth_inflation':D(memory)/(n*64)}.items():assert D(m[k])==w,(j['id'],k)
   jobs+=1
 for rec in ledger.get('input_archives',[]):
  name=rec['file'];first=last=None;gaps=[];payload=hashlib.sha256();count=0
  for line in check(z,f'{p}/traces/{name}',rec):
   f=line.split();assert len(f)==5 and f[0]=='R';t=D(f[2])*1000;assert t.is_finite() and t==int(t) and t>=0;t=int(t)
   if first is None:first=t
   if last is not None:assert t>=last;gaps.append(t-last)
   last=t;count+=1;payload.update((' '.join([f[0],f[1],f[3],f[4]])+'\n').encode())
  traceinfo[name]=(first,last,count,payload.hexdigest(),gaps);archives+=1
 for name,a in traceinfo.items():
  if '-original.' not in name:continue
  b=traceinfo[name.replace('-original.','-rotated.')];assert a[:4]==b[:4];offset=len(a[4])//2;assert b[4]==a[4][offset:]+a[4][:offset];assert Counter(a[4])==Counter(b[4])
 report={'profile':p,'metrics_recomputed':jobs,'archives_verified':archives,'timing_pairs_verified':len(traceinfo)//2,'state':ledger['state']};reports.append(report);print(json.dumps(report),flush=True)
(R/'independent-archive-check.json').write_text(json.dumps({'passed':True,'profiles':reports,'no_scientific_rerun':True,'original_primary':'incomplete_no_survivor_average','collection':'separate_prospective_unrun_only_followup'},indent=2)+'\n')
