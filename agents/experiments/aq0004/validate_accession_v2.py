"""Provisional AQ-0004 annual population ledger v2; not a recovered standard."""
import csv
from datetime import date
import hashlib
import io
import json
from pathlib import Path
import re
import sys

SCHEMA = 'aq0004.population.annual.v2'
COLUMNS = ('period_start', 'period_end', 'population_start', 'births', 'deaths',
           'net_migration', 'population_end', 'reported_adjustment')
FIELDS = ('record_id', 'geography', 'sampling_frame', 'boundary_flux', 'vintage',
          'observation_start', 'observation_end', 'release_date', 'retrieval_utc',
          'source_url', 'license', 'lineage', 'missingness', 'uncertainty',
          'adjustment_definition', 'sha256')
VOCAB = {
    'P': {'ledger', 'census', 'survey', 'transaction', 'judicial', 'derived', 'unknown'},
    'R': {'annual', 'unknown'},
    'Q': {'A', 'B', 'C', 'D', 'unknown'},
    'M': {'time', 'cohort', 'spatial', 'robust', 'unknown'},
    'E': {'bound', 'unknown'},
}


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError('duplicate JSON key: ' + key)
        obj[key] = value
    return obj


def iso_date(value):
    if not isinstance(value, str) or not re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}', value):
        raise ValueError('expected YYYY-MM-DD')
    return date.fromisoformat(value)


def integer(value):
    if not re.fullmatch(r'-?[0-9]+', value):
        raise ValueError('expected integer count')
    return int(value)


def validate(manifest_path, csv_path):
    errors, balances = [], []
    digest = None
    def report():
        return {'status': 'FAIL' if errors else 'PASS', 'errors': errors,
                'observed_sha256': digest, 'balances': balances,
                'admissibility': 'not assessed; no point estimation authorized',
                'source_authentication': 'not assessed'}
    try:
        data = Path(csv_path).read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        meta = json.loads(Path(manifest_path).read_text(encoding='utf-8'),
                          object_pairs_hook=unique_object)
        if not isinstance(meta, dict):
            raise ValueError('manifest must be a JSON object')
        for field in FIELDS:
            if not isinstance(meta.get(field), str) or not meta[field].strip():
                errors.append('missing/invalid manifest field: ' + field)
        for field, expected in [('schema', SCHEMA), ('status', 'provisional'), ('units', 'persons')]:
            if meta.get(field) != expected:
                errors.append('invalid ' + field)
        if meta.get('sha256') != digest:
            errors.append('sha256 mismatch')
        tags = meta.get('tags')
        if not isinstance(tags, dict) or set(tags) != set(VOCAB):
            errors.append('expected exactly P/R/Q/M/E tag families')
        else:
            for key, allowed in VOCAB.items():
                if not isinstance(tags[key], str) or tags[key] not in allowed:
                    errors.append('invalid tag: ' + key)
        start = iso_date(meta.get('observation_start'))
        end = iso_date(meta.get('observation_end'))
        reader = csv.reader(io.StringIO(data.decode('utf-8-sig'), newline=''), strict=True)
        if tuple(next(reader, [])) != COLUMNS:
            errors.append('invalid CSV header: expected exact v2 columns')
            return report()
        previous_date, previous_stock = start, None
        for row in reader:
            n = reader.line_num
            if len(row) != len(COLUMNS):
                errors.append(f'row {n}: invalid row width')
                continue
            try:
                a, b = map(iso_date, row[:2])
                p0, births, deaths, migration, p1 = map(integer, row[2:7])
                adjustment = None if row[7] == '' else integer(row[7])
            except ValueError as exc:
                errors.append(f'row {n}: {exc}')
                continue
            if b.year != a.year + 1 or (b.month, b.day) != (a.month, a.day):
                errors.append(f'row {n}: expected one annual interval')
            if a != previous_date:
                errors.append(f'row {n}: interval gap, overlap or reversal')
            if previous_stock is not None and p0 != previous_stock:
                errors.append(f'row {n}: stock discontinuity')
            if min(p0, births, deaths, p1) < 0:
                errors.append(f'row {n}: negative stock/birth/death')
            raw = p1 - p0 - births + deaths - migration
            unexplained = raw - (adjustment if adjustment is not None else 0)
            balances.append({'period_start': row[0], 'period_end': row[1],
                             'raw_residual': raw, 'reported_adjustment': adjustment,
                             'unexplained_residual': unexplained})
            if adjustment is not None and meta.get('adjustment_definition') in ('unknown', 'not available', None):
                errors.append(f'row {n}: adjustment definition required')
            if unexplained:
                errors.append(f'row {n}: unexplained residual {unexplained} persons')
            previous_date, previous_stock = b, p1
        if not balances:
            errors.append('no valid observation rows')
        if previous_date != end:
            errors.append('last interval does not match manifest end')
    except (OSError, ValueError, csv.Error) as exc:
        errors.append(str(exc))
    return report()


if __name__ == '__main__':
    if len(sys.argv) != 3:
        sys.exit('usage: validate_accession_v2.py manifest.json observations.csv')
    result = validate(*sys.argv[1:])
    print(json.dumps(result, indent=2, sort_keys=True))
    sys.exit(result['status'] != 'PASS')
