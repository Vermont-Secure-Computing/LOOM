#!/usr/bin/env python3
"""Provisional V2024 source adapter. No source authentication or admission."""
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path

FIELDS = ('POPESTIMATE2023', 'POPESTIMATE2024', 'NPOPCHG_2024',
          'BIRTHS2024', 'DEATHS2024', 'NATURALCHG2024', 'DOMESTICMIG2024',
          'INTERNATIONALMIG2024', 'NETMIG2024', 'RESIDUAL2024')
EXPECTED = {'06': 'California', '48': 'Texas'}


def reconcile(raw):
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig')), strict=True)
    header = reader.fieldnames or []
    if len(header) != len(set(header)) or not set(('SUMLEV', 'STATE', 'NAME') + FIELDS) <= set(header):
        raise ValueError('missing or duplicate source fields')
    rows = {}
    for row in reader:
        if None in row or None in row.values():
            raise ValueError('malformed row width')
        if row['SUMLEV'].zfill(3) != '040':
            continue
        state = row['STATE'].zfill(2)
        if state not in EXPECTED:
            continue
        if state in rows or row['NAME'] != EXPECTED[state]:
            raise ValueError('duplicate or inconsistent geography')
        if any(not re.fullmatch(r'-?[0-9]+', row[k]) for k in FIELDS):
            raise ValueError('missing or noninteger count; no imputation')
        p0, p1, change, b, d, natural, domestic, international, net, reported = [int(row[k]) for k in FIELDS]
        if min(p0, p1, b, d) < 0:
            raise ValueError('negative stock/birth/death count')
        residual = p1 - p0 - (b - d + net)
        checks = {'stock_change': p1-p0-change, 'natural_change': b-d-natural,
                  'migration': domestic+international-net, 'unexplained_residual': residual-reported}
        rows[state] = {'state': EXPECTED[state], 'period_start': '2023-07-01',
                       'period_end': '2024-07-01', 'counts': {k: int(row[k]) for k in FIELDS},
                       'calculated_residual': residual, 'checks': checks}
    if set(rows) != set(EXPECTED):
        raise ValueError('missing target state')
    return {'sha256': hashlib.sha256(raw).hexdigest(), 'bytes': len(raw),
            'rows': rows, 'status': 'PASS' if all(not any(r['checks'].values()) for r in rows.values()) else 'FAIL',
            'admissibility': 'not assessed; arithmetic only'}


def selftest():
    # Deliberately fictitious counts, not terrestrial observations.
    head = ','.join(('SUMLEV', 'STATE', 'NAME') + FIELDS) + '\n'
    ca = '040,06,California,100,107,7,9,3,6,-2,4,2,-1\n'
    tx = '040,48,Texas,100,110,10,9,3,6,2,1,3,1\n'
    raw = (head+ca+tx).encode()
    result = reconcile(raw)
    assert result['status'] == 'PASS'
    assert [result['rows'][k]['calculated_residual'] for k in ('06','48')] == [-1,1]
    assert reconcile(raw.replace(b',3,1\n', b',3,2\n'))['status'] == 'FAIL'
    for bad in (raw.replace(b',9,3,6,', b',X,3,6,'), (head+ca).encode(), (head+ca+ca+tx).encode()):
        try:
            reconcile(bad)
        except ValueError:
            continue
        raise AssertionError('malformed fixture accepted')
    print('synthetic: 6 checks passed (balance, signed residuals, mismatch, missing count, missing state, duplicate state)')


if __name__ == '__main__':
    if sys.argv[1:] == ['--selftest']:
        selftest()
    elif len(sys.argv) == 2:
        result = reconcile(Path(sys.argv[1]).read_bytes())
        print(json.dumps(result, indent=2, sort_keys=True))
        sys.exit(result['status'] != 'PASS')
    else:
        sys.exit('usage: reconcile_v2024.py --selftest | NST-EST2024-ALLDATA.csv')
