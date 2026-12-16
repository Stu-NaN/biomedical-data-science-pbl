"""Optional OCT sensitivity analysis: verify row alignment, exclude train/test code overlaps,
then resample remaining filename-code clusters. No group identifiers are exported.
"""
from pathlib import Path
import argparse, re, json
import cv2
from PIL import Image
import numpy as np
import torch
from threadpoolctl import threadpool_limits
from extract import audit_images, choose, score, placements, write


def run(root, split, out):
    def match(folder, x):
        files = sorted((split / folder).glob("*.jpeg"), key=lambda v: v.name.lower())
        assert len(files) == len(x)
        codes = []
        for f, img in zip(files, x):
            with Image.open(f) as original:
                cached = cv2.resize(np.asarray(original.convert("RGB")), (256, 256))[16:240, 16:240]
            assert np.array_equal(cached, img), "Preprocessed OCT row mismatch"
            m = re.fullmatch(r"(?:NORMAL|DME|DRUSEN|CNV)-(\d+)-\d+", f.stem)
            assert m, "Unexpected filename pattern"
            codes.append(m[1])
        return codes

    y, clean, audit = audit_images(root, "oct")
    n0 = audit["n0"]
    assert (y[:n0] == 0).all() and (y[n0:] == 1).all()
    with np.load(root / "cache/oct.npz") as z:
        train = set(match("train/NORMAL", z["train"]))
        te = z["test"]
        test = np.array(match("test/NORMAL", te[:n0]) + match("test/ABNORMAL", te[n0:]))
    overlap = np.isin(test, list(train))
    keep = clean & ~overlap
    keys, g = np.unique(test[keep], return_inverse=True)
    ng = len(keys)
    t = y[keep]
    n1 = int(t.sum())
    n0 = len(t) - n1
    print("clean n0,n1,groups:", n0, n1, ng, flush=True)
    with np.load(root / "cache/imagenet_r50_gap/oct.npz") as f:
        bank = f["train"]
        query = f["test"]
    mats = []
    rows = []
    for s in range(7):
        _, d = choose(root, "oct", s)
        ref = torch.randperm(len(bank), generator=torch.Generator().manual_seed(1000 + s))[
            :512
        ].numpy()
        order = np.argsort(-(query @ bank[ref].T), axis=1)[:, :64]
        with np.load(d / "scores.npz") as z:
            assert np.array_equal(y, z["y"])
            sc = score(
                z["test_maps"][keep].astype("f"),
                z["pixtrain_maps"].astype("f"),
                order[keep],
                s,
                z["test_score_mean"][keep],
            )
        q = np.stack([placements(t, sc[:, j]) for j in range(3)])
        mats.append(q)
        rows.append(
            dict(
                seed=s,
                n0=n0,
                n1=n1,
                raw2=int(q[0].sum()),
                global2=int(q[1].sum()),
                near2=int(q[2].sum()),
            )
        )
    # Joint cluster bootstrap, retaining both classes if the same code occurs in both.
    # Average across seeds before applying a common set of group weights.
    h = np.mean(mats, axis=0) / 2
    weights = (
        np.random.default_rng(20261216).multinomial(ng, np.ones(ng) / ng, size=2000).astype(float)
    )
    p = weights[:, g[t == 1]]
    b = weights[:, g[t == 0]]
    den = p.sum(1) * b.sum(1)
    assert den.min() > 0
    stats = dict(
        n_checked=int(len(y) + audit["train"]),
        n_overlap=int(overlap.sum()),
        n_overlap_clean=int((overlap & clean).sum()),
        n_code_overlap=len(train & set(test)),
        test_groups=len(set(test)),
        n0=n0,
        n1=n1,
        kept_groups=ng,
        bootstrap_reps=len(den),
    )
    reps = [dict(draw=i + 1) for i in range(len(den))]
    for name, j in [("vs_global", 1), ("vs_raw", 0)]:
        diff = h[2] - h[j]
        delta = 100 * (p @ diff * b).sum(1) / den
        for row, v in zip(reps, delta):
            row[name] = float(v)
        stats[name] = dict(
            estimate=float(100 * diff.mean()), interval=np.quantile(delta, [0.025, 0.975]).tolist()
        )
    print(stats)
    out.mkdir(parents=True, exist_ok=True)
    write(out, "oct_groups.csv", rows)
    write(out, "oct_replicates.csv", reps)
    (out / "oct_bootstrap.json").write_text(json.dumps(stats, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for name in ("source", "split", "out"):
        ap.add_argument("--" + name, type=Path, required=True)
    a = ap.parse_args()
    with threadpool_limits(1):
        run(a.source, a.split, a.out)
