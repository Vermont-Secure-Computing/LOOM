import csv
import hashlib
from pathlib import Path

p = Path(__file__).with_name('census-v2024-extract.csv')
print('sha256', hashlib.sha256(p.read_bytes()).hexdigest())
with p.open(newline='') as f:
    for r in csv.DictReader(f):
        delta = int(r['p_end']) - int(r['p_start'])
        assert delta == int(r['reported_change']), r['frame']
        subtotal = sum(int(r[k]) for k in ('natural_change', 'net_domestic_migration', 'net_international_migration'))
        print(r['frame'], 'delta', delta, 'component_sum', subtotal, 'residual', delta - subtotal)
