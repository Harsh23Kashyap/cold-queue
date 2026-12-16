"""Hand-derived timing and payload invariants, independent of benchmark outcomes."""
from pathlib import Path
from tempfile import TemporaryDirectory
from decimal import Decimal
from collections import Counter
import json
from rotate_arrivals import rotate,read_gaps
R=Path(__file__).resolve().parent
with TemporaryDirectory(dir=R/'qa',prefix='rotation-fixture-') as d:
    p=Path(d);source=p/'original.txt';target=p/'rotated.txt'
    times=['0.000','0.001','0.004','0.004','0.010']
    source.write_text(''.join(f'R {hex(4096+64*i)} {time} {40+i}.0 {100+i}.00\n' for i,time in enumerate(times)))
    receipt=rotate(source,target)
    actual=[line.split() for line in target.read_text().splitlines()]
    assert [x[2] for x in actual]==['0.000','0.000','0.006','0.007','0.010']
    assert [[x[0],x[1],x[3],x[4]] for x in actual]==[[x[0],x[1],x[3],x[4]] for x in [line.split() for line in source.read_text().splitlines()]]
    original=[Decimal(t)*1000 for t in times];changed=[Decimal(x[2])*1000 for x in actual]
    assert Counter(b-a for a,b in zip(original,original[1:]))==Counter(b-a for a,b in zip(changed,changed[1:]))
    try:rotate(source,target)
    except FileExistsError:pass
    else:raise AssertionError('Output overwrite allowed')
    bad=p/'bad.txt';bad.write_text('R 0x1000 0.002 50 100\nR 0x2000 0.001 50 100\n')
    try:read_gaps(bad)
    except ValueError:pass
    else:raise AssertionError('Decreasing time accepted')
    bad.write_text('R 0x1000 0.0001 50 100\nR 0x2000 0.001 50 100\n')
    try:read_gaps(bad)
    except ValueError:pass
    else:raise AssertionError('Sub-nanosecond input silently rounded')
(R/'ROTATION_PREFLIGHT.json').write_text(json.dumps({'passed':True,'scope':'Authored hand fixture only, not benchmark findings','known_gap_ns':[1,3,0,6],'known_rotated_gap_ns':[0,6,1,3],'known_rotated_timestamps_ns':[0,0,6,7,10],'payload_fields_preserved':True,'duration_preserved':True,'bad_precision_rejected':True,'decreasing_rejected':True,'overwrite_rejected':True},indent=2)+'\n')
print('Hand-derived timing and payload invariants passed')
