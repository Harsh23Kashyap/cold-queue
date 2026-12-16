"""Known-value parser checks, not scientific simulator outcomes."""
from pathlib import Path
from tempfile import TemporaryDirectory
from decimal import Decimal
import json
from parse_simulation import parse
R=Path(__file__).resolve().parent
with TemporaryDirectory(dir=R/'qa',prefix='parser-fixture-') as temporary:
    p=Path(temporary)
    (p/'latency_rows.txt').write_text('Address Arrival Ratio Latency Hit\n0x1000 0.000 50.00 0.00 0\n0x1040 1.000 50.00 30.00 1\n0x2000 2.000 50.00 170.00 0\nAverage Latency: 66.67 ns\n')
    (p/'stats.txt').write_text(''.join(f'system.shared_mem_ctrl_{i}.dram.bytesRead::total {100+i}\n' for i in range(4)))
    (p/'stdout.txt').write_text('Exiting @ tick 2000 because All CXL requests completed\n')
    a=parse(p,3)
    assert Decimal(a['latency_sum_ns'])==200 and Decimal(a['mean_latency_ns'])==Decimal(200)/3
    assert a['hits']==1 and a['misses']==2 and a['zero_latency_rows']==1
    assert Decimal(a['p95_latency_ns'])==170 and Decimal(a['p99_latency_ns'])==170
    assert a['memory_read_bytes']==406 and a['full_primary_eligible']
    (p/'stdout.txt').write_text('Artifact experiment max tick reached\n')
    b=parse(p,4)
    assert not b['full_primary_eligible'] and not b['source_completion_eligible'] and b['missing']==1
    (p/'stats.txt').write_text('system.shared_mem_ctrl_0.dram.bytesRead::total 100\n')
    try:parse(p,4)
    except ValueError:pass
    else:raise AssertionError('Missing controllers accepted')
(R/'PARSER_PREFLIGHT.json').write_text(json.dumps({'passed':True,'scope':'Hand-derived three-row fixture; no benchmark finding','mean_uses_unrounded_rows':True,'zero_latency_retained':True,'nearest_rank_tail_checked':True,'incomplete_primary_rejected':True,'missing_controllers_rejected':True},indent=2)+'\n')
print('Known-value row, tail, completion and controller checks passed')
