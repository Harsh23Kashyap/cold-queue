"""Read saved gem5 request rows without relying on rounded simulator summaries."""
from pathlib import Path
from decimal import Decimal
from math import ceil
import re

MEMORY = re.compile(r'^system\.shared_mem_ctrl_(\d+)\.dram\.bytesRead::total\s+(\d+)')

def parse(run_directory, expected_requests):
    run=Path(run_directory)
    latencies=[];hits=0
    with (run/'latency_rows.txt').open() as handle:
        for number,line in enumerate(handle,1):
            if not line.lstrip().startswith('0x'):continue
            fields=line.split()
            if len(fields)!=5:raise ValueError(f'Malformed request row {number}')
            address=int(fields[0],16);arrival=Decimal(fields[1]);ratio=Decimal(fields[2]);latency=Decimal(fields[3])
            if not all(x.is_finite() for x in (arrival,ratio,latency)):raise ValueError('Nonfinite row')
            if arrival<0 or latency<0 or not 0<=ratio<=100 or fields[4] not in ('0','1'):raise ValueError('Invalid request row')
            latencies.append(latency);hits+=int(fields[4])
    if not latencies:raise ValueError('No saved request rows')
    if len(latencies)>expected_requests:raise ValueError('More completions than input requests')
    counters={}
    with (run/'stats.txt').open() as handle:
        for line in handle:
            match=MEMORY.match(line)
            if match:counters[int(match[1])]=int(match[2])
    if set(counters)!={0,1,2,3} or sum(counters.values())<=0:raise ValueError('Missing complete positive memory counters')
    stdout=(run/'stdout.txt').read_text()
    complete='because All CXL requests completed' in stdout
    max_tick='Artifact experiment max tick reached' in stdout or 'simulate() limit reached' in stdout
    if not complete and not max_tick:raise ValueError('Unrecognized simulator termination')
    ordered=sorted(latencies);n=len(ordered)
    return {
        'requests':expected_requests,'completed':n,'missing':expected_requests-n,
        'completion_fraction':str(Decimal(n)/expected_requests),
        'full_primary_eligible':complete and n==expected_requests,
        'source_completion_eligible':Decimal(n)/expected_requests>=Decimal('0.9999'),
        'completion_marker':complete,'max_tick_marker':max_tick,
        'latency_sum_ns':str(sum(latencies,Decimal(0))),
        'mean_latency_ns':str(sum(latencies,Decimal(0))/n),
        'p95_latency_ns':str(ordered[ceil(Decimal('.95')*n)-1]),
        'p99_latency_ns':str(ordered[ceil(Decimal('.99')*n)-1]),
        'hits':hits,'misses':n-hits,'memory_read_bytes':sum(counters.values()),
        'controller_bytes':counters,'bandwidth_inflation':str(Decimal(sum(counters.values()))/(n*64)),
        'zero_latency_rows':sum(x==0 for x in latencies),
    }

if __name__=='__main__':
    import argparse,json
    parser=argparse.ArgumentParser();parser.add_argument('run_directory');parser.add_argument('expected_requests',type=int);args=parser.parse_args()
    print(json.dumps(parse(args.run_directory,args.expected_requests),indent=2))
