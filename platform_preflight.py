"""Verify the archived simulator and execute a non-benchmark compatibility fixture."""
from pathlib import Path
import hashlib,json,os,platform,subprocess,urllib.request
R=Path(__file__).resolve().parent
out=R/'platform-evidence';out.mkdir(exist_ok=True)
assert platform.system()=='Linux' and platform.machine()=='x86_64'
with urllib.request.urlopen('https://zenodo.org/api/records/22137537',timeout=60) as response:record=json.load(response)
entry=next(x for x in record['files'] if x['key']=='gem5.opt')
binary=out/'gem5.opt'
with urllib.request.urlopen(entry['links']['self'],timeout=120) as response:binary.write_bytes(response.read())
expected='e1890b15120db4eca7ce05b627dc8f4c88bb84f6c03ff4051ac4342986fd6339'
assert hashlib.sha256(binary.read_bytes()).hexdigest()==expected
binary.chmod(0o755)
with (out/'linked-libraries.txt').open('w') as linked:
 subprocess.run(['ldd',str(binary)],stdout=linked,stderr=subprocess.STDOUT,check=False)
source=R/'upstream';head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()
assert head=='c82e43ec01b447ff7b43205bbeb1674de0d5be17'
config=source/'ae_reproduce_scripts/gem5_sim_config.py'
trace=out/'smoke.txt'
# Authored sequential/repeated lines; no private or production requests.
addresses=[0x1000,0x1040,0x1000,0x2000,0x2040,0x2000,0x3000,0x3040,0x3000,0x1000,0x2000,0x3000]
trace.write_text(''.join(f'R {hex(addr)} {i*10:.3f} 50.0 100.00\n' for i,addr in enumerate(addresses)))
run=out/'smoke';run.mkdir()
command=[str(binary),f'--outdir={run}',str(config),'--trace-file',str(trace),'--output-file',str(run/'latency_rows.txt'),'--block-size','4096','--experiment','fleet']
(out/'command.json').write_text(json.dumps(command,indent=2)+'\n')
try:
 with (run/'stdout.txt').open('w') as stdout,(run/'stderr.txt').open('w') as stderr:
  p=subprocess.run(command,stdout=stdout,stderr=stderr,timeout=120)
 report={'scope':'Platform compatibility only;12authored requests are not scientific benchmark results.','binary_sha256':expected,'source_head':head,'config_sha256':hashlib.sha256(config.read_bytes()).hexdigest(),'returncode':p.returncode,'trace_requests':len(addresses),'platform':platform.platform()}
 if p.returncode!=0:report['passed']=False
 else:
  log=(run/'latency_rows.txt').read_text();stdout=(run/'stdout.txt').read_text();n=sum(line.startswith('0x') for line in log.splitlines())
  report.update(completed_row_lines=n,completion_marker='because All CXL requests completed' in stdout,passed=n==12 and 'because All CXL requests completed' in stdout)
 (out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps(report,indent=2));assert report['passed'], 'Platform fixture did not complete'
finally:
 # The binary remains upstream-owned and is not redistributed in the QA artifact.
 if binary.exists():binary.unlink()
