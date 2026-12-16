"""Optional controlled-data stage. No images, raw scores, IDs or paths in the exported tables."""
import argparse, csv, hashlib, json, sys
from pathlib import Path
import numpy as np
import torch
from sklearn.metrics import roc_auc_score
from threadpoolctl import threadpool_limits

SETS = ["zhanglab", "chexpert", "sarscov2", "isic", "br35h", "aptos", "oct"]
METHODS = ["raw", "global", "near32", "random32", "scalar32", "near16", "near64"]
EPS = 1e-4


def write(out, filename, rows):
    with (out / filename).open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def choose(root, ds, s):
    for r in ("base_r", "base"):
        d = root / "runs" / ds / r / f"seed_{s}"
        if not (d / "scores.npz").exists():
            continue
        with np.load(d / "scores.npz", allow_pickle=False) as z:
            if "test_maps" not in z.files:
                continue
        return r, d
    raise FileNotFoundError((ds, s))


def score(te, tr, idx, seed, raw):
    # The test labels deliberately do not enter this function.
    mu = tr.mean(axis=0)
    sd = tr.std(axis=0) + EPS
    n = len(te)
    result = np.zeros((n, len(METHODS)), float)
    result[:, 0] = raw
    result[:, 1] = ((te - mu) / sd).mean(axis=(1, 2, 3))
    rng = np.random.default_rng(20261216 + seed)
    for i in range(n):
        residual = te[i] - mu
        nn = tr[idx[i]]
        den = nn[:32].std(axis=0) + EPS
        result[i, 2] = (residual / den).mean()
        result[i, 3] = (
            residual / (tr[rng.choice(512, 32, replace=False)].std(axis=0) + EPS)
        ).mean()
        result[i, 4] = (residual / den.mean(axis=(1, 2), keepdims=True)).mean()
        result[i, 5] = (residual / (nn[:16].std(axis=0) + EPS)).mean()
        result[i, 6] = (residual / (nn.std(axis=0) + EPS)).mean()
    assert np.isfinite(result).all()
    return result


def audit_images(root, ds):
    with np.load(root / "cache" / f"{ds}.npz", allow_pickle=False) as z:

        def hashes(key):
            x = z[key]
            assert x.dtype == np.uint8 and x.shape[1:] == (224, 224, 3)
            return [hashlib.sha256(img.tobytes()).digest() for img in x]

        refs = hashes("train")
        tests = hashes("test")
        y = z["test_labels"].astype(int)
    assert set(y) == {0, 1} and len(tests) == len(y)
    refset = set(refs)
    conflict = {h for h, t in zip(tests, y) if t == 0} & {h for h, t in zip(tests, y) if t == 1}
    seen = set()
    take = []
    invalid = refset | conflict
    for h in tests:
        take.append(h not in invalid and h not in seen)
        seen.add(h)
    keep = np.array(take)
    row = dict(
        dataset=ds,
        train=len(refs),
        train_repeat=len(refs) - len(refset),
        n0=int((y == 0).sum()),
        n1=int(y.sum()),
        overlap=sum(h in refset for h in tests),
        test_repeat=len(tests) - len(seen),
        conflicting_hashes=len(conflict),
        clean_n0=int((y[keep] == 0).sum()),
        clean_n1=int(y[keep].sum()),
    )
    return y, keep, row


def placements(y, s):
    # Twice the concordance contribution of each positive-negative pair, ties = 1.
    a = s[y == 1, None]
    b = s[None, y == 0]
    return 2 * (a > b).astype(np.int8) + (a == b).astype(np.int8)


def run(root, out):
    out.mkdir(exist_ok=True, parents=True)
    rows = []
    audits = []
    hist = []
    comparisons = []
    prev = json.loads((root / "results/generality_1210.json").read_text(encoding="utf8"))
    for ds in SETS:
        y, keep, audit = audit_images(root, ds)
        audits.append(audit)
        print(audit, flush=True)
        with np.load(root / "cache/imagenet_r50_gap" / f"{ds}.npz", allow_pickle=False) as f:
            train = f["train"]
            query = f["test"]
        assert len(train) == audit["train"] and len(query) == len(y)
        for ft in (train, query):
            assert (
                ft.shape[1] == 2048
                and np.isfinite(ft).all()
                and np.allclose(np.linalg.norm(ft, axis=1), 1, atol=1e-4)
            )
        sums = [
            np.zeros(int(y[keep].sum()), np.int64),
            np.zeros(int((y[keep] == 0).sum()), np.int64),
        ]
        for seed in range(7):
            r, d = choose(root, ds, seed)
            meta = json.loads((d / "run_meta.json").read_text(encoding="utf8"))
            assert (
                meta["seed"] == seed and meta["dataset"] == ds and meta["protocol"]["iters"] == 400
            )
            assert meta["config"]["views"] == [0, 2] and meta["config"]["tccl_weight"] == 0.5
            with np.load(d / "scores.npz", allow_pickle=False) as z:
                assert np.array_equal(z["y"], y)
                te = z["test_maps"].astype(np.float32)
                tr = z["pixtrain_maps"].astype(np.float32)
                raw = z["test_score_mean"]
            assert te.shape == (len(y), 2, 56, 56) and tr.shape == (512, 2, 56, 56)
            assert np.isfinite(te).all() and np.isfinite(tr).all() and np.isfinite(raw).all()
            rng = torch.Generator().manual_seed(1000 + seed)
            ref = torch.randperm(len(train), generator=rng)[:512].numpy()
            order = np.argsort(-(query @ train[ref].T), axis=1)[:, :64]
            sc = score(te, tr, order, seed, raw)
            pair = placements(y[keep], sc[keep, 2]) - placements(y[keep], sc[keep, 1])
            sums[0] += pair.sum(axis=1)
            sums[1] += pair.sum(axis=0)
            rec = dict(
                dataset=ds,
                seed=seed,
                run=r,
                changed_up2=int(pair[pair > 0].sum()),
                changed_down2=int(-pair[pair < 0].sum()),
            )
            for sample, sel in [("", np.ones(len(y), bool)), ("clean_", keep)]:
                for j, m in enumerate(METHODS):
                    rank = placements(y[sel], sc[sel, j])
                    auc = roc_auc_score(y[sel], sc[sel, j])
                    assert abs(auc - rank.mean() / 2) < 1e-12
                    rec[sample + m + "_wins2"] = int(rank.sum())
            assert (
                rec["changed_up2"] - rec["changed_down2"]
                == rec["clean_near32_wins2"] - rec["clean_global_wins2"]
            )
            rows.append(rec)
            old = prev[f"{ds}/{seed}"]
            calc = lambda m: rec[m + "_wins2"] / (2 * audit["n0"] * audit["n1"]) * 100
            comparisons.append(
                dict(
                    dataset=ds,
                    seed=seed,
                    raw_vs_run_meta=calc("raw") - meta["final"]["AUROC"] * 100,
                    G_vs_archive=calc("global") - old["e2ad_global"],
                    R_vs_archive=calc("near32") - old["e2ad_retrieval"],
                    raw_vs_historical_reference=calc("raw") - old["e2ad_official"],
                )
            )
            print(ds, seed, r, round(calc("near32") - calc("global"), 5), flush=True)
        for typ, arr in zip(["pos", "neg"], sums):
            # Export sufficient statistics, not patient rows or per-image scores.
            hist.append(
                dict(dataset=ds, side=typ, n=len(arr), sum2=int(arr.sum()), sum_sq=int(arr @ arr))
            )
        write(out, "concordance.csv", rows)
        write(out, "image_audit.csv", audits)
        write(out, "paired_moments.csv", hist)
        write(out, "crosscheck.csv", comparisons)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--source", required=True, type=Path)
    ap.add_argument("--out", type=Path, default=Path(__file__).resolve().parents[1] / "data")
    args = ap.parse_args()
    with threadpool_limits(1):
        run(args.source, args.out)
