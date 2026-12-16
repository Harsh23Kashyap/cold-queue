"""Rotate emitted inter-arrival gaps without changing memory requests or duration."""
from pathlib import Path
from decimal import Decimal
from array import array
import hashlib,json

def file_digest(path):
    digest=hashlib.sha256()
    with Path(path).open("rb") as handle:
        for block in iter(lambda:handle.read(1024*1024),b""):digest.update(block)
    return digest.hexdigest()

def read_gaps(path):
    gaps=array('q');previous=None;first=None;requests=hashlib.sha256();rows=0
    with Path(path).open() as handle:
        for line in handle:
            fields=line.split()
            if len(fields)!=5 or fields[0]!='R':raise ValueError('Expected five-field read trace')
            exact=Decimal(fields[2])*1000
            if not exact.is_finite() or exact!=exact.to_integral_value():raise ValueError('Timestamp is not an integer nanosecond')
            time=int(exact)
            if time<0 or previous is not None and time<previous:raise ValueError('Negative or decreasing timestamp')
            if first is None:first=time
            if previous is not None:gaps.append(time-previous)
            previous=time;rows+=1
            requests.update((' '.join([fields[0],fields[1],fields[3],fields[4]])+'\n').encode())
    if rows<2:raise ValueError('Need at least two requests')
    return first,previous,gaps,rows,requests.hexdigest()

def gap_digest(gaps):
    digest=hashlib.sha256()
    for value in sorted(gaps):digest.update(int(value).to_bytes(8,'big',signed=False))
    return digest.hexdigest()

def rotate(source,target):
    source=Path(source);target=Path(target)
    if target.exists():raise FileExistsError('Never overwrite an existing transformed trace')
    start,end,gaps,n,request_hash=read_gaps(source);offset=len(gaps)//2;now=start
    with source.open() as inp,target.open('x') as out:
        for i,line in enumerate(inp):
            fields=line.split()
            if i:now+=gaps[(i-1+offset)%len(gaps)]
            fields[2]=f'{Decimal(now)/1000:.3f}'
            out.write(' '.join(fields)+'\n')
    actual_start,actual_end,actual_gaps,actual_n,actual_requests=read_gaps(target)
    assert (actual_start,actual_end,actual_n,actual_requests)==(start,end,n,request_hash)
    assert gap_digest(gaps)==gap_digest(actual_gaps)
    report={'source':source.name,'target':target.name,'requests':n,'rotation_left':offset,'first_ns':start,'last_ns':end,'duration_ns':end-start,'request_fields_sha256':request_hash,'gap_multiset_sha256':gap_digest(gaps),'source_sha256':file_digest(source),'target_sha256':file_digest(target),'same_request_fields':True,'same_gap_multiset':True,'same_duration':True}
    return report

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser();parser.add_argument('source');parser.add_argument('target');parser.add_argument('receipt');args=parser.parse_args()
    report=rotate(args.source,args.target);Path(args.receipt).write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
