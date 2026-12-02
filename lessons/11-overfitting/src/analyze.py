"""Re-run Lesson 11 from the provided student archive without republishing course assets."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import platform
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile

import numpy as np
import pandas as pd
import scipy
import sklearn
from threadpoolctl import threadpool_limits

BASE = Path(__file__).resolve().parents[1]
ARCHIVE_HASH = '18b46c79ea914c1f9b74edf24a226296ea851a08013f5dfe16f724d0f24ebbe7'
INPUTS = ('data/wdbc.csv', 'data/null-omics.csv', 'data/repeated-patients.csv',
          'data/manifest.json', 'scripts/run_experiments.py')
COUNTS = {'E1-complexity': 6, 'E1-sample-features': 80, 'E2-cv': 50, 'E2-case-deletion': 398,
          'E3-scaling': 2, 'E4-feature-selection': 200, 'E5-patient-split': 20,
          'E6-repeated-selection': 500, 'E7-domain-shift': 4, 'E4-k5': 200}


def write_json(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False) + '\n', encoding='utf-8')


def run(archive: Path, out: Path):
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    if digest != ARCHIVE_HASH:
        raise ValueError(f'Unexpected course ZIP SHA-256: {digest}')
    out.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix='pbl-lesson11-') as temp, ZipFile(archive) as z:
        tmp = Path(temp)
        hashes = {}
        for name in INPUTS:
            dest = tmp / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            data = z.read('11. Over-fitting/' + name)
            dest.write_bytes(data)
            hashes[name] = hashlib.sha256(data).hexdigest()
        # The original module expects its lesson directory to be three levels below a repository.
        spec = importlib.util.spec_from_file_location('course_lesson11', tmp / INPUTS[-1])
        c = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(c)
        with threadpool_limits(limits=1):
            for i in range(1, 8):
                getattr(c, f'e{i}')(out)
            extension = tmp / 'extension'
            extension.mkdir()
            assert c.K_SELECT == 20
            c.K_SELECT = 5
            c.e4(extension)
            (out / 'E4-k5.csv').write_bytes((extension / 'E4-feature-selection.csv').read_bytes())
        wdbc = pd.read_csv(tmp / 'data/wdbc.csv')
        shapes = wdbc.groupby('split').malignant.agg(records='count', malignant='sum').to_dict('index')
    frames = {key: pd.read_csv(out / f'{key}.csv') for key in COUNTS}
    for key, count in COUNTS.items():
        assert len(frames[key]) == count and not frames[key].isna().any().any(), key
    for key, frame in frames.items():
        for col in frame.columns:
            if 'auc' in col:
                assert frame[col].between(0, 1).all(), (key, col)
    assert not frames['E5-patient-split'].query('method == "group_split"').overlap_patients.any()
    assert (frames['E6-repeated-selection'].pivot(index='repeat', columns='candidates', values='reused_holdout_auc')
            .diff(axis=1).iloc[:, 1:] >= 0).all().all()
    assert shapes == {'train': {'records': 398, 'malignant': 148},
                      'validation': {'records': 171, 'malignant': 64}}
    stats = {'wdbc': shapes, 'counts': COUNTS, 'seed': 1111, 'zip_sha256': digest, 'input_sha256': hashes,
             'locked_test_label_files_opened': False, 'held_out_evaluation_performed': False,
             'scope': 'No independent real-patient test; E6 fresh audit and E7 new site are simulations.',
             'versions': {'python': platform.python_version(), 'numpy': np.__version__, 'pandas': pd.__version__,
                          'scipy': scipy.__version__, 'scikit-learn': sklearn.__version__}}
    write_json(out / 'results.json', stats)
    print(f'Validated {len(COUNTS)} evidence tables: {out}')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--archive', type=Path, required=True, help='Original Over-fitting.zip')
    p.add_argument('--output', type=Path, default=BASE / 'outputs/reproduced')
    args = p.parse_args()
    run(args.archive, args.output)


if __name__ == '__main__':
    main()
