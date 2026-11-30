"""Synthetic counterexamples; never observational records."""
import hashlib, json, tempfile
from pathlib import Path
from validate_accession import validate

HEADER = 'period,population_start,births,deaths,net_migration,population_end\n'
META = dict(record_id='synthetic-only', geography='synthetic', observation_start='2020',
            observation_end='2021', release_date='not applicable', retrieval_utc='not applicable',
            source_url='not applicable', license='generated fixture', units='persons',
            status='provisional', sampling_frame='synthetic', boundary_flux='net migration included',
            tags=dict(P='synthetic', R='annual', Q='D', M='unknown', E='bound'))
CASES = [
    ('baseline', HEADER+'2020,100,8,3,-2,103\n2021,103,7,4,1,107\n', {}),
    ('duplicate period', HEADER+'2020,100,8,3,-2,103\n2020,103,7,4,1,107\n', {}),
    ('reversed period', HEADER+'2021,100,8,3,-2,103\n2020,103,7,4,1,107\n', {}),
    ('invalid period', HEADER+'not-a-period,100,8,3,-2,103\n', {}),
    ('duplicate header', HEADER.strip()+',population_end\n2020,100,8,3,-2,999,103\n', {}),
    ('surplus cell', HEADER+'2020,100,8,3,-2,103,999\n', {}),
    ('invalid tags', HEADER+'2020,100,8,3,-2,103\n', {'tags':dict.fromkeys('PRQME','invalid')}),
    ('manifest array', HEADER+'2020,100,8,3,-2,103\n', None),
    ('reported residual', HEADER.strip()+',reported_residual\n2020,100,8,3,-2,104,1\n', {}),
]
with tempfile.TemporaryDirectory() as root:
    raw, manifest = Path(root)/'obs.csv', Path(root)/'manifest.json'
    for name, data, overrides in CASES:
        b = data.encode(); raw.write_bytes(b)
        m = [] if overrides is None else dict(META, sha256=hashlib.sha256(b).hexdigest(), **{})
        if overrides is not None: m.update(overrides)
        manifest.write_text(json.dumps(m))
        try:
            result = validate(manifest, raw)
            print(name, result['status'], result['errors'])
        except Exception as exc:
            print(name, 'EXCEPTION', type(exc).__name__, str(exc))
