"""Execute one prospectively registered profile, preserving every job attempt."""
from pathlib import Path
import argparse,gzip,hashlib,json,os,platform,shutil,subprocess,sys,time,traceback,urllib.request
from rotate_arrivals import rotate,read_gaps,file_digest
from parse_simulation import parse
R=Path(__file__).resolve().parent

def save(path,value):
    path.write_text(json.dumps(value,indent=2)+'\n')

def pack(path):
    """Verify the compressed replacement before removing a generated raw file."""
    digest=file_digest(path);target=path.with_suffix(path.suffix+'.gz')
    with path.open('rb') as inp,target.open('xb') as raw:
        with gzip.GzipFile(filename='',fileobj=raw,mode='wb',mtime=0,compresslevel=6) as out:
            shutil.copyfileobj(inp,out,1024*1024)
    check=hashlib.sha256()
    with gzip.open(target,'rb') as handle:
        for block in iter(lambda:handle.read(1024*1024),b''):check.update(block)
    assert check.hexdigest()==digest,'Compressed evidence differs from original'
    receipt={'file':target.name,'raw_sha256':digest,'gzip_sha256':file_digest(target),'raw_bytes':path.stat().st_size,'gzip_bytes':target.stat().st_size}
    path.unlink()
    return receipt

def main(profile):
    manifest=json.loads((R/'STUDY_MANIFEST.json').read_text())
    assert manifest['state']=='prospectively_frozen'
    entry=next(p for p in manifest['profiles'] if p['id']==profile)
    jobs=[j for j in manifest['jobs'] if j['profile']==profile]
    assert len(jobs)==12
    source=R/'upstream';output=R/'study-evidence'/profile;output.mkdir(parents=True,exist_ok=False)
    ledger={'profile':profile,'state':'preflight','jobs':[],'source_head':manifest['source_head'],'manifest_sha256':file_digest(R/'STUDY_MANIFEST.json'),'environment':{'platform':platform.platform(),'python':sys.version,'github_run_id':os.environ.get('GITHUB_RUN_ID')}}
    save(output/'ledger.json',ledger)
    binary=R/'gem5.opt'
    try:
        for path,name in [(source/'LICENSE','SOURCE_LICENSE.txt'),(source/'ae_reproduce_scripts/gem5_binary_metadata/LICENSE','SIMULATOR_LICENSE.txt'),(source/'ae_reproduce_scripts/gem5_binary_metadata/BINARY_NOTICE.md','BINARY_NOTICE.md')]:shutil.copyfile(path,output/name)
        assert platform.system()=='Linux' and platform.machine()=='x86_64'
        assert subprocess.check_output(['git','rev-parse','HEAD'],cwd=source,text=True).strip()==manifest['source_head']
        assert file_digest(source/entry['parameter_path'])==entry['parameter_sha256']
        for comp in manifest['compressibility']:
            path=source/'compressibility'/comp['source_file']
            assert file_digest(path)==comp['sha256']
            with path.open() as handle:count=sum(1 for line in handle)-1
            assert count==comp['row_count'],(path.name,count)
        config=source/'ae_reproduce_scripts/gem5_sim_config.py'
        assert file_digest(config)==manifest['config_sha256']
        with urllib.request.urlopen('https://zenodo.org/api/records/22137537',timeout=60) as response:record=json.load(response)
        url=next(f['links']['self'] for f in record['files'] if f['key']=='gem5.opt')
        with urllib.request.urlopen(url,timeout=180) as response,binary.open('xb') as handle:shutil.copyfileobj(response,handle)
        assert file_digest(binary)==manifest['binary_sha256'];binary.chmod(0o755)
        env=os.environ.copy();env.update(RECONSTRUCT_CACHE_DIR=str(output/'generation-cache'),OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1',MKL_NUM_THREADS='1',MPLBACKEND='Agg')
        command=[sys.executable,'synthesize_traces.py','--reconstruct',profile,'--block_sizes','1024,2048,4096','--algorithms','lz4,zstd','--no-cache']
        ledger['generation_command']=command;ledger['state']='generating';save(output/'ledger.json',ledger)
        with (output/'generation.stdout').open('w') as stdout,(output/'generation.stderr').open('w') as stderr:
            result=subprocess.run(command,cwd=source,env=env,stdout=stdout,stderr=stderr,timeout=3600)
        ledger['generation_returncode']=result.returncode
        if result.returncode:raise RuntimeError('Pinned generator failed; no replacement or retry')
        traces=source/'output_traces/reconstruct'/profile
        originals={};payload=None
        trace_output=output/'traces';trace_output.mkdir()
        for comp in manifest['compressibility']:
            codec=comp['codec'];block=comp['block_size'];key=f'{codec}-{block}'
            original=traces/'reduced'/f'{profile}_reduced_{codec}_{block}.txt'
            base=traces/'base'/f'{profile}_base_{codec}_{block}.txt'
            assert file_digest(original)==file_digest(base),'Source synthetic base differs from reduced output'
            original_target=trace_output/f'{key}-original.txt';shutil.move(original,original_target)
            # Only the duplicate generated base is discarded, after exact equality.
            base.unlink()
            start,end,gaps,count,fields_digest=read_gaps(original_target)
            identity=hashlib.sha256()
            with original_target.open() as handle:
                for line in handle:
                    f=line.split();identity.update((' '.join(f[:3])+'\n').encode())
            stamp=(start,end,count,identity.hexdigest())
            if payload is None:payload=stamp
            assert payload==stamp,'Codec variants differ in request sequence or timestamps'
            rotated=trace_output/f'{key}-rotated.txt';receipt=rotate(original_target,rotated)
            save(trace_output/f'{key}-timing-proof.json',receipt)
            originals[key]={'original':original_target,'rotated':rotated,'count':count}
        ledger['state']='simulating';save(output/'ledger.json',ledger)
        for job in jobs:
            run=output/job['id'];run.mkdir()
            trace=originals[f'{job["codec"]}-{job["block_size"]}'][job['timing']]
            expected=originals[f'{job["codec"]}-{job["block_size"]}']['count']
            command=[str(binary),f'--outdir={run}',str(config),'--trace-file',str(trace),'--output-file',str(run/'latency_rows.txt'),'--block-size',str(job['block_size']),'--experiment','fleet']
            row={**job,'state':'running','trace_sha256':file_digest(trace),'command':command,'expected_requests':expected}
            ledger['jobs'].append(row);save(output/'ledger.json',ledger);began=time.monotonic()
            try:
                with (run/'stdout.txt').open('w') as stdout,(run/'stderr.txt').open('w') as stderr:
                    process=subprocess.run(command,stdout=stdout,stderr=stderr,timeout=1200,env=env)
                row['returncode']=process.returncode
                row['state']='terminal_zero' if process.returncode==0 else 'terminal_failure'
                if process.returncode==0:row['metrics']=parse(run,expected)
            except subprocess.TimeoutExpired:row['state']='wall_timeout';row['wall_timeout_seconds']=1200
            except Exception as error:row['state']='parse_or_execution_failure';row['error']=repr(error)
            row['elapsed_seconds']=time.monotonic()-began
            row['evidence_files']=[]
            for path in sorted(run.iterdir()):
                if path.is_file():row['evidence_files'].append(pack(path))
            save(output/'ledger.json',ledger)
        ledger['input_archives']=[pack(p) for p in sorted(trace_output.glob('*.txt'))]
        ledger['state']='terminal_all_attempted';save(output/'ledger.json',ledger)
        print(json.dumps({'profile':profile,'state':ledger['state'],'attempted':len(ledger['jobs'])}))
    except Exception as error:
        ledger['state']='terminal_preparation_failure';ledger['error']=repr(error);ledger['traceback']=traceback.format_exc()
        attempted={j['id'] for j in ledger['jobs']}
        for row in ledger['jobs']:
            if row['state']=='running':row['state']='terminal_wrapper_failure'
        ledger['jobs'] += [{**job,'state':'not_run_due_preparation_failure'} for job in jobs if job['id'] not in attempted]
        save(output/'ledger.json',ledger)
        # Preserve the generated inputs on a failed preparation, not just its error.
        generated=source/'output_traces/reconstruct'/profile
        if generated.exists():
            partial=output/'partial-generation';partial.mkdir(exist_ok=True)
            for path in generated.rglob('*.txt'):
                relative=path.relative_to(generated)
                destination=partial/relative;destination.parent.mkdir(parents=True,exist_ok=True)
                shutil.move(path,destination)
                pack(destination)
        # Preserve partial generation and provenance if preparation failed.
        for name in ['LICENSE','BINARY_NOTICE.md']:
            for path in source.rglob(name):
                if '.git' not in path.parts:shutil.copyfile(path,output/f'{name}.txt');break
        raise
    finally:
        if binary.exists():binary.unlink()

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('profile',choices=[f'tr{i}' for i in range(10)]);args=parser.parse_args();main(args.profile)
